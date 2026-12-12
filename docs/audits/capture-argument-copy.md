# Capture argument copying

The capture parser now keeps the argument slice it already built after the separator. Re-appending each argument copied the growing array repeatedly. The ordering, literal arguments, mode selection, command execution, report shape, and exit behavior are preserved.

Fourteen alternating measurements per revision ran the real capture CLI with 10,000 synthetic arguments in isolated workspaces and manual mode. This exercises argument parsing without starting a workload. On the installed Kujo runtime and Intel macOS, median end-to-end time was 9,790 ms before and 2,617 ms after. Each run confirmed that manual mode recorded no executed command argv.

Both versions passed `bash scripts/verify.sh`, including CLI fixtures and the hardening suite. The first baseline attempt lacked Git parent history for the artifact gate. Fetching the parent resolved that setup issue.
