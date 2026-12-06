"""Measure caption line breaks with headless Chrome (no screenshots).

Usage: python measure-captions.py <captions.json> <quoteIdx>
Prints the rendered lines for each caption inside the XhsVideo caption box (916px wide).
"""

from __future__ import annotations

import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
body { margin: 0; font-family: "PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif; }
.cap { position: absolute; left: 72px; width: 916px; text-align: center; }
</style></head><body><div id="host"></div><pre id="out"></pre>
<script>
const items = __ITEMS__;
const quoteIdx = __QUOTE__;
const host = document.getElementById('host');
const out = [];
for (const [i, text] of items.entries()) {
  const el = document.createElement('div');
  el.className = 'cap';
  el.style.fontSize = (i === quoteIdx ? 58 : 48) + 'px';
  el.style.lineHeight = 1.56;
  el.style.fontWeight = i === quoteIdx ? 800 : 600;
  el.textContent = text;
  host.appendChild(el);
  const node = el.firstChild;
  const lines = [];
  let lastTop = null;
  for (let k = 0; k < node.length; k++) {
    const r = document.createRange();
    r.setStart(node, k); r.setEnd(node, k + 1);
    const rect = r.getClientRects()[0];
    if (!rect) continue;
    if (lastTop === null || Math.abs(rect.top - lastTop) > 4) { lines.push(''); lastTop = rect.top; }
    lines[lines.length - 1] += text[k];
  }
  out.push(String(i).padStart(2, '0') + ' [' + lines.length + '] ' + lines.join(' / ') + '  (w=' + Math.round(el.getBoundingClientRect().width) + ')');
}
document.getElementById('out').textContent = out.join('\\n');
</script></body></html>
"""


def main() -> None:
    captions = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    quote_idx = int(sys.argv[2])
    page = PAGE.replace("__ITEMS__", json.dumps([c["text"] for c in captions], ensure_ascii=False))
    page = page.replace("__QUOTE__", str(quote_idx))
    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "measure.html"
        html_path.write_text(page, encoding="utf-8")
        result = subprocess.check_output(
            [str(CHROME), "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
             "--virtual-time-budget=2000", "--dump-dom", html_path.as_uri()],
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
    start = result.find('<pre id="out">')
    end = result.find("</pre>", start)
    print(html.unescape(result[start + len('<pre id="out">'):end]))


if __name__ == "__main__":
    main()
