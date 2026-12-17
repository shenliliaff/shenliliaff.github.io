#!/usr/bin/env bash
# Segmented render + concat for XhsFuchengWangzheGame (1234 frames).
set -euo pipefail
cd /c/Users/anfeng/shenliliaff.github.io/video
BIN=node_modules/.bin/remotion.cmd
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
FF=node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe

for spec in "0-308:seg-wangzhe-1" "309-617:seg-wangzhe-2" "618-926:seg-wangzhe-3" "927-1233:seg-wangzhe-4"; do
  frames="${spec%%:*}"
  name="${spec##*:}"
  echo "[render] $name frames=$frames $(date +'%H:%M:%S')"
  "$BIN" render XhsFuchengWangzheGame "out/$name.mp4" \
    --frames="$frames" --crf=20 --concurrency=1 --browser-executable="$CHROME"
  echo "[done] $name $(date +'%H:%M:%S')"
done

echo "[concat] $(date +'%H:%M:%S')"
"$FF" -y -loglevel warning -f concat -safe 0 \
  -i out/concat-fucheng-wangzhe-game.txt -c copy \
  out/2026-12-14-xhs-fucheng-wangzhe-game.mp4
echo "[finished] $(date +'%H:%M:%S')"
