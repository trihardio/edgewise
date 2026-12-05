"""Fetch a URL with plain requests, save raw bytes under the scratchpad, convert PDF to text with PDFKit (swift) or HTML to text,
then print only lines matching the given regex (with a little context). Usage: fetch_text.py URL REGEX [maxlines]"""
from __future__ import annotations
import hashlib, re, subprocess, sys
from pathlib import Path
import requests

SCR = Path("/private/tmp/claude-501/s/262340811227/scratchpad/dl")
HERE = Path(__file__).resolve().parent


def get_text(url: str) -> str:
    SCR.mkdir(parents=True, exist_ok=True)
    h = hashlib.md5(url.encode()).hexdigest()[:10]
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (compatible; edgewise-research/0.1)"}, timeout=40)
    if r.status_code != 200:
        return f"HTTP {r.status_code}"
    if r.content[:4] == b"%PDF":
        p = SCR / f"{h}.pdf"; p.write_bytes(r.content)
        t = SCR / f"{h}.txt"
        subprocess.run(["swift", str(HERE / "pdf_text.swift"), str(p), str(t)], capture_output=True, text=True, cwd=str(SCR))
        return t.read_text(errors="ignore") if t.exists() else "pdf extract failed"
    txt = r.text
    txt = re.sub(r"(?is)<(script|style).*?</\1>", " ", txt)
    txt = re.sub(r"<[^>]+>", " ", txt)
    return re.sub(r"[ \t]+", " ", txt)


if __name__ == "__main__":
    url, rx = sys.argv[1], sys.argv[2]
    mx = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    text = get_text(url)
    print("chars", len(text), "| head:", text[:150].replace("\n", " "))
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    n = 0
    for i, l in enumerate(lines):
        if re.search(rx, l, re.I):
            print(f"[{i}]", l[:330]); n += 1
            if n >= mx: break
