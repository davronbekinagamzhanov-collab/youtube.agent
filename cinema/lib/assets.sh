#!/bin/bash
# assets.sh outdir (env MOON=1 EARTH=1)
set -e; H=$(cd "$(dirname "$0")"; pwd); S=$H/../ep049; mkdir -p "$1"
[ "$MOON" != 1 ] || ${PY:-python3} "$H/moonmap.py" "$S/moon.jpg" "$1"
[ "$EARTH" != 1 ] || cp "$S"/earth_* "$1"/
