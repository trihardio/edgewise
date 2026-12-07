"""Read cached Binance announcement bodies (data/cache/binance_announcements/<code>.json) as plain text."""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ANN = ROOT / "data" / "cache" / "binance_announcements"


def _walk(n, out):
    if isinstance(n, dict):
        if n.get("node") == "text":
            out.append(n.get("text", ""))
        if n.get("tag") in ("p", "li", "br", "tr", "h1", "h2", "h3", "h4"):
            out.append("\n")
        for c in n.get("child", []) or []:
            _walk(c, out)
    elif isinstance(n, list):
        for c in n:
            _walk(c, out)


def article(code: str) -> dict:
    d = json.loads((ANN / f"{code}.json").read_text())["data"]
    b = d["body"]
    if b.lstrip().startswith("{"):
        out = []
        _walk(json.loads(b), out)
        txt = "".join(out)
    else:  # older articles carry HTML
        txt = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?i)<br\s*/?>|</(p|li|div|tr|h\d)>", "\n", b)))
    txt = "\n".join(l.strip() for l in txt.splitlines() if l.strip())
    return {"code": code, "title": d["title"], "publish_ms": d["publishDate"], "text": txt}
