# Case directory contention

Two concurrent captures reported success for the same case directory in two attempts of Linux CI run 48377414729. The capture directory now starts as a private sibling and the runtime publishes it using an atomic no-replace rename. The losing writer receives the existing directory error and removes its empty staging directory. Explicit overwrite retains its existing behavior for an already present case.

The collision test synchronizes both callers just before creating their staging directories, checks that one succeeds and one fails, and verifies that the evidence root retains a single case with no staging directory. The local verification suite and the strengthened test passed with Kujo 1.8.1.
