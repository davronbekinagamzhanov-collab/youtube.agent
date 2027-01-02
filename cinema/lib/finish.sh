#!/bin/bash
# finish.sh raw.mp4 mix.wav captions.ass out.mp4 : glow, colour, captions, sound (seconds, no new render)
g="format=gbrp,colorchannelmixer=gg=.985:bb=1.04,split[a][b];[b]curves=all='0/0 0.62/0 1/0.75',gblur=sigma=26[b2];[a][b2]blend=all_mode=screen:all_opacity=0.55,format=yuv444p,eq=saturation=1.22:contrast=1.06:gamma=1.0"
# rich colours (from ep055) are already bright: only a light glow. Old films: GRADE=old in their finish.sh
[ "$GRADE" = old ] || g="format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/0.6',gblur=sigma=22[b2];[a][b2]blend=all_mode=screen:all_opacity=0.25,format=yuv444p,eq=saturation=1.04:contrast=1.03"
ffmpeg -y -loglevel error -i "$1" -i "$2" -filter_complex "[0:v]$g,format=yuv420p,ass=$3:fontsdir=$(dirname "$0")/../../video/public/fonts[v]" -map "[v]" -map 1:a -c:v libx264 -crf 17 -c:a aac -b:a 192k -movflags +faststart -shortest "$4"
