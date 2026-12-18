#!/usr/bin/env python3
"""Output equivalence: prove that a change writes the same bytes.

Zola's users publish the bytes it writes. That makes the output tree part of
the product, so a change to the code that produces it either writes identical
bytes, or writes different ones on purpose and says which. This tool answers
which of the two happened, instead of leaving it to a reviewer's judgement.

How it works: build the fixture sites twice — once from a git ref in a detached
worktree, once from the working tree — and compare a sha256 of every file in
each output tree. Release builds, because that is what people run.

Usage:
    scripts/dev/equiv.py record [--ref REF] [--repeat N]   # baseline from REF
    scripts/dev/equiv.py compare              # build the working tree, diff it
    scripts/dev/equiv.py status               # is there current evidence? (the OUT gate)
    scripts/dev/equiv.py clean                # drop the recorded artifacts

Artifacts live in `.claude/context/`, which is gitignored: they describe one
working tree at one moment, and are worthless to anybody else.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(os.environ.get("ZOLA_DEV_ROOT", Path(__file__).resolve().parents[2]))
STATE = ROOT / ".claude" / "context"
BASELINE = STATE / "equiv-baseline.json"
RESULT = STATE / "equiv-result.json"

# The fixture sites that get built. test_sites_invalid is excluded: it exists to
# fail, so it has no output tree to compare.
SITES = ("test_site", "test_site_i18n")

# Paths whose behaviour reaches the output bytes. Kept in step with the `scope`
# of the OUT pillar in scripts/dev/doctrine.toml.
OUT_SCOPE = (
    "components/site/src/",
    "components/render/src/",
    "components/markdown/src/",
    "components/templates/src/",
    "components/content/src/",
)


def run(argv: list[str], cwd: Path, quiet: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        argv,
        cwd=cwd,
        text=True,
        capture_output=quiet,
        env={**os.environ, "RUSTFLAGS": os.environ.get("ZOLA_DEV_RUSTFLAGS", "")},
    )


def git(*args: str, cwd: Path | None = None) -> str:
    proc = subprocess.run(
        ["git", *args], cwd=cwd or ROOT, capture_output=True, text=True, check=False
    )
    return proc.stdout.strip() if proc.returncode == 0 else ""


def default_ref() -> str:
    for upstream in ("origin/master", "master", "origin/next", "next"):
        base = git("merge-base", "HEAD", upstream)
        if base:
            return base
    return git("rev-parse", "HEAD~1") or "HEAD"


def hash_tree(root: Path) -> dict[str, str]:
    """sha256 of every file in an output tree, keyed by relative path."""
    out: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        out[path.relative_to(root).as_posix()] = h
    return out


def build_sites(source: Path, label: str, repeat: int = 1) -> tuple[dict, dict[str, set[str]]]:
    """Build every fixture site from `source` and hash what each one wrote.

    With `repeat > 1` each site is built that many times and the hashes are
    compared across runs. Any file that differs between two builds of the *same*
    tree is nondeterministic — its content does not depend on the change under
    test, so comparing it would report noise as a finding.

    The detection is a heuristic and cannot be anything else: a file whose
    instability comes from iterating a two-element hash set produces the same
    bytes about half the time, so `repeat=2` misses it about half the time.
    Three runs was measured to catch every unstable file in the current fixtures;
    `--repeat` raises it. Anything that slips through appears as an ordinary
    difference, which is the safe direction — it gets looked at.

    This is not a hypothetical guard. The first real run of this tool found that
    `test_site_i18n` emits its translation list in a different order on every
    build, because `Library.translations` is an `AHashMap<_, AHashSet<_>>` and
    `find_translations` does not sort what it iterates. `CLAUDE.md` states the
    invariant that forbids exactly this; the existing test for it covers
    taxonomies only.
    """
    print(f"  building {label} (release)…", flush=True)
    proc = run(["cargo", "build", "--release"], cwd=source)
    if proc.returncode != 0:
        tail = (proc.stdout + proc.stderr).strip().splitlines()[-15:]
        raise SystemExit("cargo build failed in " + str(source) + ":\n" + "\n".join(tail))
    binary = source / "target" / "release" / "zola"
    if not binary.is_file():
        raise SystemExit(f"no binary at {binary} after a successful build")

    trees: dict[str, dict[str, str]] = {}
    unstable: dict[str, set[str]] = {}
    for site in SITES:
        site_dir = source / site
        if not site_dir.is_dir():
            continue
        runs: list[dict[str, str]] = []
        for _ in range(repeat):
            with tempfile.TemporaryDirectory(prefix=f"zola-equiv-{site}-") as tmp:
                out = Path(tmp) / "public"
                proc = run(
                    [str(binary), "--root", str(site_dir), "build", "--output-dir", str(out)],
                    cwd=source,
                )
                if proc.returncode != 0:
                    tail = (proc.stdout + proc.stderr).strip().splitlines()[-15:]
                    raise SystemExit(f"building {site} from {label} failed:\n" + "\n".join(tail))
                runs.append(hash_tree(out))
        trees[site] = runs[0]
        noisy = {
            rel
            for rel in runs[0]
            if any(later.get(rel) != runs[0][rel] for later in runs[1:])
        }
        if noisy:
            unstable[site] = noisy
        note = f", {len(noisy)} nondeterministic" if noisy else ""
        print(f"    {site}: {len(trees[site])} files{note}", flush=True)
    return trees, unstable


def scope_fingerprint() -> tuple[str, list[str]]:
    """A hash of the current content of every changed output-path file.

    Evidence recorded before an edit must not count as evidence after it. The
    fingerprint changes whenever any file in scope changes, including uncommitted
    edits, so `status` can tell stale evidence from current evidence.
    """
    changed = [
        f
        for f in git("diff", "--name-only", default_ref(), "HEAD").splitlines()
        + git("diff", "--name-only", "HEAD").splitlines()
        + git("diff", "--cached", "--name-only").splitlines()
        if any(f.startswith(p) for p in OUT_SCOPE)
    ]
    changed = sorted(set(changed))
    h = hashlib.sha256()
    for rel in changed:
        path = ROOT / rel
        h.update(rel.encode())
        h.update(path.read_bytes() if path.is_file() else b"<deleted>")
    return h.hexdigest(), changed


def seed_untracked_build_inputs(work: Path) -> list[str]:
    """Copy gitignored files under `vendor/` into a fresh worktree.

    `vendor/giallo/builtin.zst` is required by `include_bytes!` at compile time
    and is excluded by the `*.zst` line in `.gitignore`, so a tree checked out
    from git alone does not build. A detached worktree is exactly that, which is
    why this exists.

    It is a workaround, not a fix: the same gap means a fresh `git clone` of this
    fork cannot be compiled either. That belongs in `vendor/README.md` and in the
    `.gitignore`, not in a script — but until it is fixed, equivalence testing
    would be impossible without it.
    """
    seeded: list[str] = []
    listed = subprocess.run(
        ["git", "ls-files", "--others", "--ignored", "--exclude-standard", "--", "vendor"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    for rel in listed.stdout.splitlines():
        src = ROOT / rel
        if not src.is_file():
            continue
        dst = work / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        seeded.append(rel)
    return seeded


def cmd_record(ref: str | None, repeat: int) -> int:
    ref = ref or default_ref()
    resolved = git("rev-parse", ref)
    if not resolved:
        print(f"cannot resolve ref '{ref}'", file=sys.stderr)
        return 2
    STATE.mkdir(parents=True, exist_ok=True)
    print(f"recording the output of {ref} ({resolved[:9]})")
    with tempfile.TemporaryDirectory(prefix="zola-equiv-src-") as tmp:
        work = Path(tmp) / "tree"
        proc = subprocess.run(
            ["git", "worktree", "add", "--detach", str(work), resolved],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            print("git worktree add failed:\n" + proc.stderr, file=sys.stderr)
            return 1
        try:
            seeded = seed_untracked_build_inputs(work)
            if seeded:
                print(f"  seeded {len(seeded)} gitignored build input(s): {', '.join(seeded[:3])}")
            # Several times, so a file that is unstable on its own is not
            # later reported as something this change did.
            trees, unstable = build_sites(work, f"{ref} ({resolved[:9]})", repeat=repeat)
        finally:
            subprocess.run(
                ["git", "worktree", "remove", "--force", str(work)], cwd=ROOT, capture_output=True
            )
    BASELINE.write_text(
        json.dumps(
            {
                "ref": ref,
                "commit": resolved,
                "trees": trees,
                "unstable": {site: sorted(files) for site, files in unstable.items()},
            },
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    print(f"wrote {BASELINE.relative_to(ROOT)}")
    total_unstable = sum(len(f) for f in unstable.values())
    if total_unstable:
        print()
        print(f"NOTE: {total_unstable} output file(s) differ between two builds of the")
        print("      same tree. They are excluded from comparison — their content does")
        print("      not depend on your change. This is a defect in its own right:")
        for site, files in sorted(unstable.items()):
            for rel in sorted(files)[:5]:
                print(f"        {site}: {rel}")
            if len(files) > 5:
                print(f"        {site}: … and {len(files) - 5} more")
    return 0


def cmd_compare() -> int:
    if not BASELINE.is_file():
        print("no baseline recorded. Run:\n    scripts/dev.sh equiv record")
        return 1
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    print(f"comparing the working tree against {base['ref']} ({base['commit'][:9]})")
    trees, _ = build_sites(ROOT, "working tree")
    unstable = {site: set(files) for site, files in base.get("unstable", {}).items()}

    diffs: list[str] = []
    skipped = 0
    for site in sorted(set(base["trees"]) | set(trees)):
        old = base["trees"].get(site, {})
        new = trees.get(site, {})
        noisy = unstable.get(site, set())
        for rel in sorted(set(old) | set(new)):
            if rel in noisy:
                skipped += 1
                continue
            if rel not in new:
                diffs.append(f"{site}: REMOVED {rel}")
            elif rel not in old:
                diffs.append(f"{site}: ADDED   {rel}")
            elif old[rel] != new[rel]:
                diffs.append(f"{site}: CHANGED {rel}")
    if skipped:
        print(f"  ({skipped} nondeterministic file(s) excluded — see the baseline)")

    fingerprint, changed = scope_fingerprint()
    RESULT.write_text(
        json.dumps(
            {
                "baseline": base["commit"],
                "fingerprint": fingerprint,
                "scope_files": changed,
                "identical": not diffs,
                "diffs": diffs,
            },
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )

    print()
    if not diffs:
        total = sum(len(t) for t in trees.values())
        print(f"IDENTICAL — {total} output files, byte for byte.")
        return 0
    print(f"DIFFERENT — {len(diffs)} output file(s) moved:")
    for d in diffs[:60]:
        print(f"  {d}")
    if len(diffs) > 60:
        print(f"  … and {len(diffs) - 60} more")
    print()
    print("This is a result, not a failure. If the change is *about* the output,")
    print("say so in the commit message and name what moved. If it is not, this")
    print("is a bug in the change.")
    return 0


def cmd_status() -> int:
    """The OUT gate: is there current equivalence evidence for this change?"""
    fingerprint, changed = scope_fingerprint()
    if not changed:
        print("OUT: no output-path file changed; nothing to prove.")
        return 0
    if not RESULT.is_file():
        print(f"{len(changed)} output-path file(s) changed with no equivalence evidence:")
        for f in changed[:10]:
            print(f"    {f}")
        print("\n    Record it:")
        print("        scripts/dev.sh equiv record   # baseline from the merge base")
        print("        scripts/dev.sh equiv compare  # build this tree and diff")
        return 1
    result = json.loads(RESULT.read_text(encoding="utf-8"))
    if result.get("fingerprint") != fingerprint:
        print("the recorded equivalence evidence predates the current edits.")
        print("\n    Re-run:\n        scripts/dev.sh equiv compare")
        return 1
    if result.get("identical"):
        print("OUT: output is byte-identical to the baseline.")
        return 0
    n = len(result.get("diffs", []))
    print(f"OUT: {n} output file(s) differ from the baseline — reviewed and recorded.")
    for d in result.get("diffs", [])[:10]:
        print(f"    {d}")
    return 0


def cmd_clean() -> int:
    for p in (BASELINE, RESULT):
        if p.is_file():
            p.unlink()
            print(f"removed {p.relative_to(ROOT)}")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="equiv.py")
    ap.add_argument("command", nargs="?", default="status",
                    choices=["record", "compare", "status", "clean"])
    ap.add_argument("--ref", help="the git ref to compare against (default: merge base)")
    ap.add_argument("--repeat", type=int, default=3, metavar="N",
                    help="build the baseline N times to find nondeterministic output "
                         "(default: 3)")
    args = ap.parse_args(argv[1:])

    if args.command in ("record", "compare") and shutil.which("cargo") is None:
        print("cargo is not installed; output equivalence needs a release build.", file=sys.stderr)
        return 2

    return {
        "record": lambda: cmd_record(args.ref, max(1, args.repeat)),
        "compare": cmd_compare,
        "status": cmd_status,
        "clean": cmd_clean,
    }[args.command]()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
