V=$1; NAME=$2; cd /home/user/work/k4; for p in $(ls $V/p_*.mp4 | sort); do echo "file '$(basename $p)'"; done > $V/l.txt
ffmpeg -v error -y -f concat -i $V/l.txt -c copy $V/vid.mp4; ffmpeg -v error -y -i $V/vid.mp4 -c:v libx264 -crf $3 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 $V/v.mp4
for n in "mix:$NAME" "mix_bez:${NAME}_bez_muzike"; do ffmpeg -v error -y -i $V/v.mp4 -i $V/${n%%:*}.wav -map 0:v -map 1:a -c:v copy -af alimiter=limit=0.89:level=false -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart ${n##*:}.mp4; done
