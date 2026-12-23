#!/bin/sh
# Build the report PDF.
#   report/build.sh <Firstname> <GitHub repo URL> ["sentence naming any help used"]
# Output: ACC2N_AGV_0.1a_<Firstname>_Electrical.pdf in the project root.
set -e
[ $# -ge 2 ] || { echo "usage: $0 <Firstname> <GitHub repo URL> [help sentence]" >&2; exit 1; }
cd "$(dirname "$0")"
HELP=""; [ -n "$3" ] && HELP=" $3"
out="$(cd .. && pwd)/ACC2N_AGV_0.1a_$1_Electrical.pdf"
sed -e "s|{{GITHUB}}|$2|g" -e "s|{{HELP}}|$HELP|g" report.html > .build.html
chromium --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$out" "file://$(pwd)/.build.html" 2>/dev/null
rm -f .build.html
echo "wrote $out"
