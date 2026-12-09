#!/bin/bash
# One matrix job: character sequences for the shot, Blender frames f0..f1, then a chunk mp4 (full) or JPG stills (test).
set -u
cd "$(dirname "$0")/.."
SHOT=$1; F0=$2; F1=$3; STEP=$4; RES=$5; FAST=$6; NAME=$7; MODE=$8; SAMPLES=${9:-16}
mkdir -p out_part logs .tmp
T0=$(date +%s)
node tools/render_chars.mjs "${SHOT:0:3}" > "logs/${NAME}_chars.txt" 2>&1 || { echo "CHARS FAILED"; tail -30 "logs/${NAME}_chars.txt"; }
T1=$(date +%s)
D=".tmp/fr_$NAME"; mkdir -p "$D"
RC_SAMPLES=$SAMPLES RC_STEP=$STEP RC_RES=$RES RC_FAST=$FAST "${BLENDER:-blender}" -b -P "blender/shots_k/$SHOT.py" -- "$(pwd)/$D/f" anim "$F0" "$F1" > "logs/${NAME}_blender.txt" 2>&1
T2=$(date +%s)
n=$(ls "$D" | grep -c png || true)
{ echo "shot $SHOT frames $F0-$F1 step $STEP res $RES fast $FAST"; echo "chars $((T1-T0)) s, blender $((T2-T1)) s, rendered $n"; grep -E "Error|Traceback|rror:" "logs/${NAME}_blender.txt" | grep -v "ModuleNotFound\|addon\|strokes set" | head -20; } > "logs/${NAME}_summary.txt"
grep -B3 -A12 "^Traceback" "logs/${NAME}_blender.txt" | head -60 >> "logs/${NAME}_summary.txt"
tail -c 3000 "logs/${NAME}_blender.txt" >> "logs/${NAME}_summary.txt"
cat "logs/${NAME}_summary.txt" | head -40
if [ "$MODE" = "test" ]; then
  for f in "$D"/*.png; do [ -f "$f" ] && ffmpeg -loglevel error -y -i "$f" -q:v 3 "out_part/${SHOT}_$(basename "$f" .png).jpg"; done
else
  [ "$n" -gt 0 ] && ffmpeg -loglevel error -y -framerate 30 -start_number "$F0" -i "$D/f%04d.png" -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p "out_part/${NAME}.mp4"
fi
cp "logs/${NAME}_summary.txt" out_part/ 2>/dev/null
[ "$n" -gt 0 ]
