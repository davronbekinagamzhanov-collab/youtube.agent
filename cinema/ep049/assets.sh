#!/bin/bash
# assets.sh outdir : everything film.py loads besides geometry
set -e; H=$(cd "$(dirname "$0")"; pwd); mkdir -p "$1"; ${PY:-python3} "$H/moonmap.py" "$H/moon.jpg" "$1"; cp "$H"/earth_* "$1"/
