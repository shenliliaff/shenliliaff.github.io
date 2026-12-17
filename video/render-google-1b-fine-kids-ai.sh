#!/bin/bash
# 分段渲染 + concat 拼接 xhs-google-1b-fine-kids-ai
set -e
cd /c/Users/anfeng/shenliliaff.github.io/video

REMOTION="./node_modules/.bin/remotion.cmd"
BROWSER="C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT="out"
ID="XhsGoogle1bFineKidsAi"
BASE="$OUT/seg-googlekids"

echo "=== 段1 0-297 ==="
"$REMOTION" render "$ID" "$BASE-1.mp4" --frames=0-297 --crf=20 --concurrency=1 --browser-executable="$BROWSER"
echo "=== 段2 298-595 ==="
"$REMOTION" render "$ID" "$BASE-2.mp4" --frames=298-595 --crf=20 --concurrency=1 --browser-executable="$BROWSER"
echo "=== 段3 596-893 ==="
"$REMOTION" render "$ID" "$BASE-3.mp4" --frames=596-893 --crf=20 --concurrency=1 --browser-executable="$BROWSER"
echo "=== 段4 894-1191 ==="
"$REMOTION" render "$ID" "$BASE-4.mp4" --frames=894-1191 --crf=20 --concurrency=1 --browser-executable="$BROWSER"

echo "=== concat 拼接 ==="
cat > /tmp/concat-googlekids.txt << 'EOF'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-googlekids-1.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-googlekids-2.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-googlekids-3.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-googlekids-4.mp4'
EOF
FFMPEG="./node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe"
"$FFMPEG" -y -f concat -safe 0 -i /tmp/concat-googlekids.txt -c copy "$OUT/2026-12-17-xhs-google-1b-fine-kids-ai.mp4"
echo "=== 完成 ==="
ls -la "$OUT/2026-12-17-xhs-google-1b-fine-kids-ai.mp4"
