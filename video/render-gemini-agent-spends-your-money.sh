#!/bin/bash
# 分段渲染 + concat 拼接 xhs-gemini-agent-spends-your-money
set -e
cd /c/Users/anfeng/shenliliaff.github.io/video

REMOTION="./node_modules/.bin/remotion.cmd"
BROWSER="C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT="out"
ID="XhsGeminiAgentSpendsYourMoney"
BASE="$OUT/seg-gemini"

echo "=== 段1 0-296 ==="
"$REMOTION" render "$ID" "$BASE-1.mp4" --frames=0-296 --crf=20 --concurrency=1 --browser-executable="$BROWSER"
echo "=== 段2 297-593 ==="
"$REMOTION" render "$ID" "$BASE-2.mp4" --frames=297-593 --crf=20 --concurrency=1 --browser-executable="$BROWSER"
echo "=== 段3 594-890 ==="
"$REMOTION" render "$ID" "$BASE-3.mp4" --frames=594-890 --crf=20 --concurrency=1 --browser-executable="$BROWSER"
echo "=== 段4 891-1188 ==="
"$REMOTION" render "$ID" "$BASE-4.mp4" --frames=891-1188 --crf=20 --concurrency=1 --browser-executable="$BROWSER"

echo "=== concat 拼接 ==="
cat > /tmp/concat-gemini.txt << 'EOF'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-gemini-1.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-gemini-2.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-gemini-3.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/seg-gemini-4.mp4'
EOF
FFMPEG="./node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe"
"$FFMPEG" -y -f concat -safe 0 -i /tmp/concat-gemini.txt -c copy "$OUT/2026-12-15-xhs-gemini-agent-spends-your-money.mp4"
echo "=== 完成 ==="
ls -la "$OUT/2026-12-15-xhs-gemini-agent-spends-your-money.mp4"
