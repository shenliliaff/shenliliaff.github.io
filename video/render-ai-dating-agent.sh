#!/usr/bin/env bash
# Segmented render for XhsAiDatingAgent (1292 frames) to avoid long-render 404s.
set -e
cd /c/Users/anfeng/shenliliaff.github.io/video
REMOTION=node_modules/.bin/remotion.cmd
FFMPEG=node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
OUTDIR=out

render_seg() {
  local start=$1 end=$2 name=$3
  echo "=== rendering $name (frames $start-$end) ==="
  "$REMOTION" render XhsAiDatingAgent "$OUTDIR/$name.mp4" \
    --frames="$start-$end" --crf=20 --concurrency=1 \
    --browser-executable="$CHROME" 2>&1 | tail -4
}

render_seg 0 323 _seg-dating-0-323
render_seg 324 647 _seg-dating-324-647
render_seg 648 971 _seg-dating-648-971
render_seg 972 1291 _seg-dating-972-1291

echo "=== all segments rendered, concat ==="
cat > "$OUTDIR/concat-dating.txt" <<'EOF'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/_seg-dating-0-323.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/_seg-dating-324-647.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/_seg-dating-648-971.mp4'
file 'C:/Users/anfeng/shenliliaff.github.io/video/out/_seg-dating-972-1291.mp4'
EOF
"$FFMPEG" -y -v warning -f concat -safe 0 -i "$OUTDIR/concat-dating.txt" -c copy \
  "$OUTDIR/2026-12-13-xhs-ai-dating-agent.mp4" 2>&1 | tail -8
echo "=== DONE ==="
ls -l "$OUTDIR/2026-12-13-xhs-ai-dating-agent.mp4"
