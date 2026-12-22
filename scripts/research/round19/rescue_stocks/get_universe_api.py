"""Point-in-time S&P 500 / 400 / 600 members: the Wikipedia list as it stood on each quarter's first day (old page revisions, wikitext).
-> data/snaps.json {index: {date: [tickers]}}"""
import json, re, time, urllib.parse, urllib.request, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"
def get(**q):
    u = "https://en.wikipedia.org/w/api.php?format=json&formatversion=2&" + urllib.parse.urlencode(q)
    for i in range(9):
        try: time.sleep(2); return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0 (python-urllib)"}), timeout=90).read())
        except Exception as e:
            err = e; w = int((getattr(e, "headers", None) and e.headers.get("Retry-After")) or 20 * (i + 1)); print("wait", w, e, flush=True); time.sleep(w)
    raise err
def ticks(x):
    m = [i for w in ("elected changes", "ecent changes", "ecent and announced") for i in [h.start() for h in re.finditer(r"==[^=\n]*" + w, x)]]
    x = x[:min(m)] if m else x
    a = re.findall(r"\{\{\s*(?:New ?York ?Stock ?Exchange|NYSE|Nyse|NASDAQ|Nasdaq|NasdaqSymbol|NyseSymbol|BATS|Cboe|CBOE|AMEX|NYSE American|NYSE Arca|NYSEAMERICAN)[^|{}]*\|\s*([A-Za-z][A-Za-z.\-]{0,6})\s*[|}]", x)
    a += re.findall(r"\[https?://(?:www\.)?(?:nyse|nasdaq|quotes\.nasdaq|amex)[^\s\]]*\s+([A-Z][A-Z.\-]{0,6})\]", x)
    if len(a) < 300: a += re.findall(r"(?m)^\|\s*([A-Z][A-Z.]{0,5})\s*(?:\|\||$)", x)
    return sorted({t.upper().replace(".", "-") for t in a})
