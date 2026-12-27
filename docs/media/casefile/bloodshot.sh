#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${BLOODSHOT:?Set BLOODSHOT to a configured Bloodshot checkout}"
cp casefile.blood "$BLOODSHOT/src/examples/flagship/"
(cd "$BLOODSHOT" && ./scripts/bloodshot verify casefile && ./scripts/bloodshot render casefile target/casefile.mp4 --no-audio)
cp "$BLOODSHOT/target/casefile.mp4" archive.mp4
