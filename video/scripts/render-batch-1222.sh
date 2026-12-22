#!/usr/bin/env bash
set -euo pipefail
cd /c/Users/anfeng/shenliliaff.github.io/video
COMP="$1"
OUT="$2"
shift 2
LOG="scripts/_render-${OUT}.log"
: > "$LOG"
i=0
for SPEC in "$@"; do
  S="${SPEC%:*}"
  E="${SPEC#*:}"
  echo "[seg $i] $S-$E $(date +%H:%M:%S)" >> "$LOG"
  node_modules/.bin/remotion.cmd render "$COMP" "out/_seg-${OUT}-${i}.mp4" \
    --frames="${S}-${E}" --crf=20 --concurrency=1 \
    --browser-executable="C:/Program Files/Google/Chrome/Application/chrome.exe" >> "$LOG" 2>&1
  i=$((i+1))
done
LIST="out/concat-${OUT}.txt"
: > "$LIST"
for j in 0 1 2 3; do
  printf "file 'C:/Users/anfeng/shenliliaff.github.io/video/out/_seg-%s-%d.mp4'\n" "$OUT" "$j" >> "$LIST"
done
node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe -y -loglevel error \
  -f concat -safe 0 -i "$LIST" -c copy "out/${OUT}.mp4" >> "$LOG" 2>&1
rm -f out/_seg-${OUT}-*.mp4 "$LIST"
echo "[done] out/${OUT}.mp4 $(date +%H:%M:%S)" >> "$LOG"
