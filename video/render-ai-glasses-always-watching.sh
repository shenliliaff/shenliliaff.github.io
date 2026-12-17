#!/usr/bin/env bash
# Segmented render + concat for XhsAiGlassesAlwaysWatching (1338 frames).
set -euo pipefail
cd /c/Users/anfeng/shenliliaff.github.io/video
BIN=node_modules/.bin/remotion.cmd
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
FF=node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe

for spec in "0-333:seg-glasses-1" "334-667:seg-glasses-2" "668-1001:seg-glasses-3" "1002-1337:seg-glasses-4"; do
  frames="${spec%%:*}"
  name="${spec##*:}"
  echo "[render] $name frames=$frames $(date +'%H:%M:%S')"
  "$BIN" render XhsAiGlassesAlwaysWatching "out/$name.mp4" \
    --frames="$frames" --crf=20 --concurrency=1 --browser-executable="$CHROME"
  echo "[done] $name $(date +'%H:%M:%S')"
done

echo "[concat] $(date +'%H:%M:%S')"
"$FF" -y -loglevel warning -f concat -safe 0 \
  -i out/concat-ai-glasses-always-watching.txt -c copy \
  out/2026-12-10-xhs-ai-glasses-always-watching.mp4
echo "[finished] $(date +'%H:%M:%S')"
