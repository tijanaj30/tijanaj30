#!/bin/bash
# in frames nameFadeStart end dur out — streaming (no trimmed branches => no buffering)
cd /home/user/work/sync
ffmpeg -v error -y -i $1 -loop 1 -framerate 30 -i ../v4/maskB.png -loop 1 -framerate 30 -i ../v4/maskN.png -framerate 30 -i $2/f%05d.png -filter_complex "
[0:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv444p,split=4[a][b][c][d];
[b]crop=1080:840:0:1080,gblur=sigma=7,format=rgba[bb];[1:v]format=gray,crop=1080:840:0:1080[mb];[bb][mb]alphamerge[bm];
[c]crop=1080:460:0:1080,gblur=sigma=12:enable='lt(t,2.9)',format=rgba[cc];[2:v]format=gray,crop=1080:460:0:1080[mn];[cc][mn]alphamerge,fade=t=out:st=$3:d=0.35:alpha=1[cm];
[d]boxblur=18:2:enable='gte(t,$4-0.1)',format=yuva444p,fade=t=in:st=$4:d=0.4:alpha=1[bl];
[a][bm]overlay=0:1080:shortest=1:format=yuv444[x];[x][cm]overlay=0:1080:enable='lt(t,2.8)':format=yuv444[y];
[y][bl]overlay=enable='gte(t,$4)':format=yuv444[z];[z][3:v]overlay=0:0:shortest=1:format=yuv444,format=yuv420p[v]" \
-map "[v]" -map 0:a:0 -t $5 -c:v libx264 -crf 15 -preset fast -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart $6
