"""Step 2e: read news articles about tender offers (pre-July-2023, where www.idx.id has no disclosures).
Plain GET, UA "Edgewise", 1.3 s apart. A site that refuses (403/429) is recorded and skipped, never retried or disguised.
usage: python fetch_articles.py --urls article_urls.txt --cache <dir>   (text goes to <cache>, a status table to stdout)
"""
from __future__ import annotations
import argparse, hashlib, html, re, time
from pathlib import Path
import requests

UA = {"User-Agent": "Edgewise"}

def to_text(h: str) -> str:
    h = re.sub(r"(?is)<(script|style|noscript|svg|header|footer|nav)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)</(p|div|h\d|li|br|tr)>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    return re.sub(r"[ \t\r\f]+", " ", re.sub(r"\n\s*\n+", "\n", t)).strip()

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--urls", required=True); ap.add_argument("--cache", required=True); a = ap.parse_args()
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    for u in [x.strip() for x in open(a.urls) if x.strip() and not x.startswith("#")]:
        p = cache / (hashlib.sha1(u.encode()).hexdigest()[:12] + ".txt")
        if p.exists(): print("cached", u[-70:]); continue
        time.sleep(1.3)
        try: r = requests.get(u, headers=UA, timeout=45)
        except requests.RequestException as e: print("ERR", e.__class__.__name__, u[-70:]); continue
        if r.status_code != 200: print("HTTP", r.status_code, u[-70:]); continue
        p.write_text(u + "\n" + to_text(r.text), encoding="utf-8"); print("ok", len(r.text), u[-70:], flush=True)

if __name__ == "__main__":
    main()
