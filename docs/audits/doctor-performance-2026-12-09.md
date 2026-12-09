# CaseFile doctor performance

The diagnostic command checks the repository and branch without collecting capture-only Git details. Capture still records status, diff statistics, recent commits and HEAD according to configuration.

On Intel macOS and Kujo 1.8.1, the median across eleven alternating runs in a disposable Git worktree with 8,000 untracked files fell from 1,475.57 ms to 909.59 ms. Runtime version probing was disabled in both runs to isolate the Git work. Diagnostic output matched exactly, and a Git wrapper recorded eight processes before and three after.

The help, syntax, lint, CLI, hardening, artifact and whitespace checks in `scripts/verify.sh` passed on Kujo 1.8.1.
