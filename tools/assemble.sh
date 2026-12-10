#!/bin/bash
# Gather the matrix outputs (parts/), then: test -> contact sheets in review/<tag>/; full -> shots, edit, captions, sound, final + phone copy in out/.
set -u
cd "$(dirname "$0")/.."
MODE=$1; TAG=$2
RV="review/$TAG"; mkdir -p "$RV/logs" out public/shots
cp parts/*_summary.txt "$RV/logs/" 2>/dev/null
SHOTS=$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('plan.json'))['shots']))")
if [ "$MODE" = "test" ]; then
  for s in $SHOTS; do
    ls parts/${s}_f*.jpg >/dev/null 2>&1 || continue
    i=0; args=""; lab=""
    for f in parts/${s}_f*.jpg; do args="$args -i $f"; i=$((i+1)); done
    ffmpeg -loglevel error -y $args -filter_complex "$(for j in $(seq 0 $((i-1))); do echo -n "[$j:v]scale=270:480[s$j];"; done)$(for j in $(seq 0 $((i-1))); do echo -n "[s$j]"; done)hstack=inputs=$i" -q:v 3 "$RV/$s.jpg" 2>/dev/null || cp parts/${s}_f0001.jpg "$RV/$s.jpg"
  done
  exit 0
fi
# full: concat chunks per shot
for s in $SHOTS; do
  ls parts/${s}_[0-9]*.mp4 >/dev/null 2>&1 || { echo "MISSING $s"; continue; }
  : > .tmp_list.txt; for f in $(ls parts/${s}_[0-9]*.mp4 | sort); do echo "file '$(pwd)/$f'" >> .tmp_list.txt; done
  ffmpeg -loglevel error -y -f concat -safe 0 -i .tmp_list.txt -c copy "public/shots/$s.mp4"
  echo "$s $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 public/shots/$s.mp4)"
done
python3 tools/edit.py
npx remotion render FinalK .tmp/final_v.mp4 --codec=h264 --crf=14 --concurrency=4 --log=error
AF="highpass=f=30,lowpass=f=15500,aresample=192000,alimiter=limit=0.6:attack=0.5:release=80:level=false,aresample=48000,volume=0.8dB"   # native aac overshoots up to +5 dB on dense HF; only 320k stays under -1 dBTP
COL="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -loglevel error -y -i .tmp/final_v.mp4 -i public/audio/mix.wav -map 0:v -map 1:a -af "$AF" -vf "scale=in_range=full:out_range=tv,format=yuv420p" $COL -c:v libx264 -preset slow -b:v 9M -maxrate 12M -bufsize 18M -c:a aac -b:a 320k -shortest -movflags +faststart out/kartofel_1080.mp4
ffmpeg -loglevel error -y -i out/kartofel_1080.mp4 -c:v libx264 -preset slow -b:v 2850k -pass 1 -passlogfile .tmp/p2 -an -f mp4 /dev/null
ffmpeg -loglevel error -y -i out/kartofel_1080.mp4 -c:v libx264 -preset slow -b:v 2850k -pass 2 -passlogfile .tmp/p2 $COL -c:a copy -movflags +faststart out/kartofel_phone.mp4
{ ls -la out; ffmpeg -hide_banner -nostats -i out/kartofel_1080.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -14; } > "$RV/report.txt"
ffmpeg -loglevel error -y -i out/kartofel_1080.mp4 -vf "select=not(mod(n\,45)),scale=216:384,tile=10x5" -frames:v 1 -q:v 3 "$RV/sheet.jpg"
cat "$RV/report.txt"
