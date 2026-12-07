"""Fetch the full body of every Binance announcement that may be a delisting or Monitoring Tag event.

Source list: the catalog lists pump round 1 cached in data/cache/news_events/binance_cat{48,49,161}.json
(Binance CMS list API, releaseDate in ms UTC). Bodies come from Binance's public CMS detail API with a plain
Python client (default urllib User-Agent, no browser disguise). Raw answers go to data/cache/binance_announcements/
<code>.json; an answer is kept only if Binance's own status code is "000000" and the body is non-empty and its
title equals the list title (a refusal sent as HTTP 200 is rejected and not cached).
"""
import json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "data" / "cache" / "news_events"
OUT = ROOT / "data" / "cache" / "binance_announcements"
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode={}"

PAT = re.compile(
    r"Binance (Will )?Delists?\b|Vote to Delist Results|Futures Will Delist|Delisting of USD|Futures to Suspend Trading|"
    r"Monitoring Tag|Futures Will Discontinue Support for (?!.*Multi-Assets)", re.I)
SKIP = re.compile(r"COIN-M|Coin-Margined|BUSD|Options|Leveraged Tokens|Margin Pairs$|ZAR Trading Pairs|Stablecoin Trading Pairs", re.I)


def candidates():
    arts = {}
    for c in (48, 49, 161):
        for x in json.loads((SRC / f"binance_cat{c}.json").read_text()):
            arts.setdefault(x["id"], x)
    return sorted((x for x in arts.values() if PAT.search(x["title"]) and not SKIP.search(x["title"])),
                  key=lambda x: x["releaseDate"])


def fetch(x):
    f = OUT / f"{x['code']}.json"
    if f.exists():
        return "cached"
    b = urllib.request.urlopen(urllib.request.Request(URL.format(x["code"])), timeout=30).read()
    j = json.loads(b)
    d = j.get("data") or {}
    ok = j.get("code") == "000000" and d.get("body") and d.get("title", "").strip() == x["title"].strip()
    if not ok:
        return f"REJECTED code={j.get('code')} msg={j.get('message')}"
    f.write_bytes(b)
    return "ok"


if __name__ == "__main__":
    xs = candidates()
    print("candidates", len(xs))
    bad = 0
    for x in xs:
        try:
            s = fetch(x)
        except Exception as e:  # network error: report, do not cache
            s = f"ERROR {e}"
        if s not in ("ok", "cached"):
            bad += 1
            print(x["code"], x["title"][:80], s)
        if s == "ok":
            time.sleep(0.5)
    print("done, problems:", bad)
