#!/bin/bash
# sheet.sh video.mp4 step : contact sheet -> ~/w/s.png + loudness + size
ffmpeg -loglevel error -y -i "$1" -vf "select='not(mod(n,${2:-21}))',scale=216:-1,tile=13x5" -frames:v 1 ~/w/s.png
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames:format=duration,size -of compact "$1"; ffmpeg -hide_banner -i "$1" -af ebur128=peak=true -f null - 2>&1 | grep -E " I:|Peak:" | tail -2
