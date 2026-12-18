#!/bin/bash
# mixv.sh base.mp4 speech.wav overlay_dir music.wav music_gain sfx.wav out.mp4 dur
B=$1;S=$2;O=$3;M=$4;G=$5;X=$6;OUT=$7;D=$8
ffmpeg -v error -y -i $B -framerate 30 -i $O/f%05d.png -filter_complex "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]" -map "[v]" -r 30 -c:v libx264 -crf 18 -preset medium -an /tmp/claude-0/vv.mp4
ffmpeg -v error -y -i $S -i $M -i $X -filter_complex "[0:a]aresample=48000,loudnorm=I=-15:TP=-2:LRA=9,apad=whole_dur=$D,asplit=2[s1][s2];[1:a]atrim=0:$D,volume=$G[m];[m][s1]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=450[md];[2:a]atrim=0:$D[x];[s2][md][x]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[a]" -c:a aac -b:a 192k /tmp/claude-0/aa.m4a
ffmpeg -v error -y -i /tmp/claude-0/vv.mp4 -i /tmp/claude-0/aa.m4a -c:v copy -c:a copy -shortest $OUT
