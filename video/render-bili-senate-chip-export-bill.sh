#!/usr/bin/env bash
# Segmented render + concat for BiliSenateChipExportBill (1393 frames).
set -euo pipefail
cd /c/Users/anfeng/shenliliaff.github.io/video
BIN=node_modules/.bin/remotion.cmd
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
FF=node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe

for spec in "0-347:seg-chip-bili-1" "348-696:seg-chip-bili-2" "697-1044:seg-chip-bili-3" "1045-1392:seg-chip-bili-4"; do
  frames="${spec%%:*}"
  name="${spec##*:}"
  echo "[render] $name frames=$frames $(date +'%H:%M:%S')"
  "$BIN" render BiliSenateChipExportBill "out/$name.mp4" \
    --frames="$frames" --crf=20 --concurrency=1 --browser-executable="$CHROME"
  echo "[done] $name $(date +'%H:%M:%S')"
done

cat > out/concat-chip-bili.txt <<'EOF'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-chip-bili-1.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-chip-bili-2.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-chip-bili-3.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-chip-bili-4.mp4'
EOF

echo "[concat] $(date +'%H:%M:%S')"
"$FF" -y -loglevel warning -f concat -safe 0 \
  -i out/concat-chip-bili.txt -c copy \
  out/2026-12-21-B-senate-chip-export-bill.mp4
echo "[finished] $(date +'%H:%M:%S')"
