#!/bin/bash
# usage: mix.sh frames_dir music.wav music_gain out.mp4 [sfx.wav]
F=$1; M=$2; G=$3; O=$4; X=$5; D=64
ffmpeg -v error -y -framerate 30 -i $F/f%05d.jpg -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -an /tmp/claude-0/v_$$.mp4
if [ -n "$X" ]; then EXTRA="-i $X"; SX="[3:a]volume=1.0[sx];"; MIXN=3; SXL="[sx]"; else EXTRA=""; SX=""; MIXN=2; SXL=""; fi
ffmpeg -v error -y -i vo_clean.wav -i $M -i vo_clean.wav $EXTRA -filter_complex "\
[0:a]aresample=48000,apad=whole_dur=$D,asplit=2[v1][v2];\
[1:a]atrim=0:$D,volume=$G[mu];\
[mu][v1]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500:makeup=1[md];$SX\
[v2][md]${SXL}amix=inputs=$MIXN:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]" -map "[out]" -c:a aac -b:a 192k /tmp/claude-0/a_$$.m4a
ffmpeg -v error -y -i /tmp/claude-0/v_$$.mp4 -i /tmp/claude-0/a_$$.m4a -c:v copy -c:a copy -shortest $O
rm -f /tmp/claude-0/v_$$.mp4 /tmp/claude-0/a_$$.m4a
