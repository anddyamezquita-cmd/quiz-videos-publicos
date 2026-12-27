#!/bin/bash
set -e
KEY=$1; N=$2
B=/tmp/claude-0/s/445530316420/scratchpad/qbase; D=/tmp/claude-0/s/445530316420/scratchpad/vids/$KEY; OUT=/home/user/quizzes
mkdir -p $D $OUT && cd $D
cp $B/{render.py,narr.py,audio2.py,music2.py,thumb_gen.py} . && cp $B/*.wav . && ln -sfn ../../voices voices_link
python3 $B/make_data.py $KEY
python3 narr.py >/dev/null
python3 render.py info >/dev/null
python3 -c "
import render as R
for kind,st,du,arg in R.segs:
    for f in (0.1,0.5,0.95): R.frame(st+du*f)"
TOTAL=$(python3 -c "import json;print(json.load(open('segs.json'))['total'])")
python3 music2.py $(python3 -c "print($TOTAL+5)")
fluidsynth -ni -g 0.7 -r 44100 -F music.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 music.mid >/dev/null 2>&1
python3 audio2.py >/dev/null
for k in 0 1 2 3; do python3 render.py chunk $k 4 & done; wait
printf "file chunk_%d.mp4\n" 0 1 2 3 > list.txt
ffmpeg -v error -y -f concat -i list.txt -i audio2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest body.mp4
python3 thumb_gen.py $OUT/${N}_${KEY}_miniatura.jpg
ffmpeg -v error -y -loop 1 -t 1.5 -framerate 30 -i $OUT/${N}_${KEY}_miniatura.jpg -i fanfare.wav -i body.mp4 -filter_complex "[0:v]scale=1920:1080:flags=lanczos,format=yuv420p,setsar=1,fps=30[v0];[1:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:1.5,volume=0.7[a0];[2:v]fps=30,setsar=1[v1];[2:a]aresample=44100,aformat=channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $OUT/${N}_${KEY}.mp4
python3 -c "
import json; J=json.load(open('segs.json'))
for k,s,d,a in J['segs']:
    if k in('level','end'): s+=1.5; print(k,a,'%d:%02d'%(int(s)//60,int(s)%60))" > chapters.txt
echo "LISTO $KEY $(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/${N}_${KEY}.mp4)"
