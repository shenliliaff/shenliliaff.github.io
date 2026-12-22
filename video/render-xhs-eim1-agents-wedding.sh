#!/usr/bin/env bash
# Segmented render + concat for XhsEim1AgentsWedding (1258 frames).
set -euo pipefail
cd /c/Users/anfeng/shenliliaff.github.io/video
BIN=node_modules/.bin/remotion.cmd
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
FF=node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe

for spec in "0-314:seg-eim1-xhs-1" "315-629:seg-eim1-xhs-2" "630-943:seg-eim1-xhs-3" "944-1257:seg-eim1-xhs-4"; do
  frames="${spec%%:*}"
  name="${spec##*:}"
  echo "[render] $name frames=$frames $(date +'%H:%M:%S')"
  "$BIN" render XhsEim1AgentsWedding "out/$name.mp4" \
    --frames="$frames" --crf=20 --concurrency=1 --browser-executable="$CHROME"
  echo "[done] $name $(date +'%H:%M:%S')"
done

cat > out/concat-eim1-xhs.txt <<'EOF'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-eim1-xhs-1.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-eim1-xhs-2.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-eim1-xhs-3.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-eim1-xhs-4.mp4'
EOF

echo "[concat] $(date +'%H:%M:%S')"
"$FF" -y -loglevel warning -f concat -safe 0 \
  -i out/concat-eim1-xhs.txt -c copy \
  out/2026-12-21-xhs-eim1-agents-wedding.mp4
echo "[finished] $(date +'%H:%M:%S')"
