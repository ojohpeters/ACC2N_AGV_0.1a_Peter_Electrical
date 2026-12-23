#!/bin/sh
# Runs the four simulations with ngspice and draws the figures. About 5 minutes in total
# (the rails test with the switching converters is the slow one).
cd "$(dirname "$0")" || exit 1
mkdir -p out
for t in system fault driver rails; do
    echo "== ngspice tb_$t.cir"
    ngspice -b "tb_$t.cir" > "out/$t.log" 2>&1 || echo "   FAILED, see out/$t.log"
done
PY=python3; /usr/bin/python3 -c "import matplotlib" 2>/dev/null && PY=/usr/bin/python3
$PY plot.py "$@"
