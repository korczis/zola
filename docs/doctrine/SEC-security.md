# SEC — Security

**Tier**: `pre-commit` (ratcheted) · **Checker**: `security` in `scripts/dev/doctrine.py`
**Bypass**: per-site `// SEC:<RULE>_OK — reason` marker

## The rule

Five patterns are checked on every non-test Rust file in `components/` and
`src/`, plus the workspace manifest. A finding either gets fixed, gets an
explicit marker accepting the risk, or is already in the baseline.

## Why these five

Zola is a build tool that reads files a site author controls and, in three
places, fetches URLs those files name. That is the whole threat model, and it is
narrower than a web application's — there is no request handler, no database, no
authentication. So the rules are the ones that actually apply to it, rather than
an OWASP checklist transplanted from somewhere else.

| Rule | Pattern | Why it matters here |
| ---- | ------- | ------------------- |
| `HARDCODED_SECRET` | `api_key`/`secret`/`password`/`token`/`private_key` assigned a string literal of 8+ characters | A secret in the tree is a secret in every fork and every git object, forever |
| `COMMAND_INJECTION` | `Command::new` whose program is built by `format!` | Zola runs no subprocesses today; this rule exists so that the first one to be added is deliberate |
| `UNBOUNDED_FETCH` | `.copy_to(...)`, or `.bytes()`/`.text()` on a response, in a file that imports an HTTP client | `zola check` and `load_data` fetch URLs written in site content. A host that streams forever makes the build allocate until it dies |
| `NO_TIMEOUT` | an HTTP client built without `.timeout(...)` | Same surface: a host that accepts the connection and never answers hangs the build with no diagnostic |
| `PATCHED_DEPENDENCY` | a `[patch.crates-io]` entry not mentioned in `vendor/README.md` | A patched dependency is a fork of somebody else's code compiled into a binary people install. The risk is not that it exists — it is that it exists and nobody remembers why, so it is never dropped |

The `UNBOUNDED_FETCH` and `NO_TIMEOUT` rules are restricted to files that
actually import `reqwest` or `ureq`. `.text()` is a method on plenty of local
types — the first draft of this checker flagged a heading in the markdown
renderer. A gate that cries wolf gets bypassed, so the narrowing is part of the
rule, not an implementation detail.

## Banned

```rust
let client = Client::builder().user_agent(UA).build();      // no timeout
let body = response.text()?;                                 // unbounded read
Command::new(format!("{tool}-helper"))                       // program from a format
const TOKEN: &str = "ghp_realLookingSecretValue";            // hardcoded credential
```

## Safe

```rust
let client = Client::builder()
    .user_agent(UA)
    .timeout(Duration::from_secs(10))
    .build()?;

let mut buf = Vec::new();
response.take(MAX_BODY_BYTES).read_to_end(&mut buf)?;        // capped

Command::new("helper").args(["--mode", mode])                // fixed program, argument list
let token = std::env::var("GITHUB_TOKEN")?;                  // from the environment
```

## Accepting a finding

Put the marker on the finding's line or the line above it, with the reason:

```rust
// SEC:HARDCODED_OK — test fixture, not a credential
const FAKE_KEY: &str = "0123456789abcdef";
```

The marker is the point. An accepted risk that is a grep away is auditable; a
deleted check is not.

## The recorded debt

Five findings existed when this pillar landed and are recorded in
`scripts/dev/doctrine-baseline.json`:

| Site | Rule |
| ---- | ---- |
| `components/link_checker/src/lib.rs` | `NO_TIMEOUT`, `UNBOUNDED_FETCH` |
| `components/templates/src/functions/load_data.rs` | `NO_TIMEOUT` ×2, `UNBOUNDED_FETCH` |

They are real. `zola check` against a site that links to a host which accepts
connections and never responds will hang with no diagnostic, and one that
streams an endless body will allocate until the process dies.

They are not fixed here because a timeout changes observable behaviour: builds
that used to hang would start failing, which is a user-visible change needing
its own commit and its own `CHANGELOG.md` entry. Installing a checker and
changing what the tool does are two different changes, and folding them together
is exactly what `AGENTS.md` forbids.

```bash
scripts/dev.sh doctrine debt        # the current list
scripts/dev.sh doctrine --update    # after fixing one, in its own commit
```

## Running it

```bash
scripts/dev.sh doctrine check --pillar SEC
```
