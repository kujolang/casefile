# Changelog

## [1.0.3] - 2026-12-22

- Verify native capture and CLI behavior with Kujo 1.11.0.
- Claim capture directories atomically, preflight imports and render captured commands and notes as inert evidence.
- Read inventory manifests on demand and skip unnecessary Git probes during doctor checks.

- Add the source `kennel.toml` with package metadata, CLI export, and Kujo 1.8.1 minimum runtime.
- Use the default Kujo VM in command examples and CLI verification; `--interpreter` remains optional.
- Match the ecosystem's monochrome version, license, and built-with-Kujo badges.

## [1.0.2] - 2026-10-21

- Require patched Node.js for JavaScript smoke checks and CI tooling.
- Preserve the existing local capture, redaction, bundle, and cleanup contracts.

## [1.0.1] - 2026-10-14

### Fixed

- Redact command arguments, names, notes, Git/environment metadata and complete private-key blocks by default.
- Validate configuration before capture, reject output/show symlinks and constrain retention to completed timestamped bundles.
- Bound imported logs and optional version probes, honor collection switches, and report truncation and write/deletion failures.
- Write artifacts atomically and publish the completion manifest last; invalidate it before forced replacement.
- Preserve exclusive directory creation on Windows with inherited parent ACLs and normalize drive-qualified utility paths.

### Compatibility

- Existing commands and exit codes remain; `case.json` adds security metadata. Consumers must tolerate additional fields.
- Invalid configurations and unsafe output paths that were previously accepted are now rejected. Log limits are 0–16777216 bytes.
- Use a private output root on Windows and serialize forced rewrites with cleanup. Existing completed bundles remain readable; redaction does not rewrite old bundles.
- CaseFile still requires Git and POSIX utilities (available through Git for Windows), and does not provide a hostile-workspace sandbox.

## [1.0.0]

Initial public release. Earlier changes are preserved in Git history.
