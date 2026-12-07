import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffmpeg.exe"
SRC = ROOT / "public" / "media" / "clips-cheap-api-scam" / "r1"
OUT = ROOT / "out" / "xhs-cheap-api-scam-frames"
OUT.mkdir(parents=True, exist_ok=True)

clips = [
    ("c1-editing.mp4", "11"),
    ("c2-phone.mp4", "8"),
    ("c3-money.mp4", "5"),
    ("c4-server.mp4", "7"),
    ("c5-papers.mp4", "4.5"),
]
for name, t in clips:
    out = OUT / f"{name}.png"
    subprocess.run(
        [str(FFMPEG), "-y", "-loglevel", "error", "-ss", t, "-i", str(SRC / name), "-frames:v", "1", str(out)],
        check=True,
    )
    print("wrote", out)
