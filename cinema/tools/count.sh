#!/bin/bash
# count.sh epNNN : how much was written only for this episode, and how much came from the library (bytes of code)
cd "$(dirname "$0")/../.."; E=cinema/$1; own=$(cat $E/film.cpp $([ $(wc -c <$E/film.py) -gt 600 ] && echo $E/film.py $E/camui.py $E/finish.sh) | wc -c); lib=$(cat cinema/lib/*.hpp cinema/lib/*.py | wc -c); grep -q lib.hpp $E/film.cpp || lib=0
echo "$1 | $(wc -l <$E/film.cpp) строк сцены | своё $((own/1024)) КБ | из библиотеки $((lib/1024)) КБ | нового $((100*own/(own+lib)))%"
