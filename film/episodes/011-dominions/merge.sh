set -eu
printf "file '%s'\n" seg/s*.mp4 > all.txt
ffmpeg -v warning -y -f concat -safe 0 -i all.txt -i mix.wav -map 0:v -map 1:a -c:v copy -af "aresample=48000,volume=3.55dB,alimiter=limit=0.82:attack=4:release=65:level=false:latency=true" -c:a aac -b:a 192k -ar 48000 -metadata title="Dominions | The nine angelic orders IV" -metadata artist="Via Sacra" -metadata:s:a:0 language=eng -movflags +faststart ViaSacra_011_Dominions_v1.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,nb_frames -of compact ViaSacra_011_Dominions_v1.mp4
