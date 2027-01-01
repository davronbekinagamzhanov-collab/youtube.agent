#!/bin/bash
# what film.py loads besides geometry. Moon: MOON=1, Earth: EARTH=1 (costs seconds)
exec env MOON=0 EARTH=0 bash "$(dirname "$0")/../lib/assets.sh" "$1"
