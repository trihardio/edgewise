"""Build the event table (announcement lists only: dates + titles, no prices) from cached Binance and Upbit lists.

Types: DELIST_SPOT ("Binance Will Delist A, B on date"), DELIST_PERP (Binance Futures delists USDT-margined perps),
MONITOR (monitoring tag added), LIST_SPOT (Binance Will List / Lists X), UPBIT_KRW (first Upbit KRW-market notice of a coin),
REMOVE_PAIRS (title only; classified later from the body). One row per (announcement, coin) with a Binance USDT-M perp.
Row fields: t_known = releaseDate (UTC) / Upbit first_listed_at, perp symbol, perp first candle (from bars < CUT only).
"""
import json, re, sys, time
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L

D = ROOT / "data" / "cache" / "news_events"
OUT = L.OUT
arts = {}
for c in (48, 49, 161):
    for x in json.loads((D / f"binance_cat{c}.json").read_text()):
        arts.setdefault(x["id"], x)
A = sorted(arts.values(), key=lambda x: x["releaseDate"])
perps = set(json.loads((L.CACHE / "perp_coin_symbols.json").read_text()))

def perp_of(tk):
    return next((p for p in (f"{tk}USDT", f"1000{tk}USDT", f"1000000{tk}USDT", f"1M{tk}USDT") if p in perps), None)

TK = re.compile(r"^[A-Z0-9]{2,12}$")
def tickers_list(s):
    par = re.findall(r"\(([A-Z0-9]{2,12})\)", s)
    if par:
        return par
    return [t for t in (x.strip() for x in re.split(r",|&|\band\b", s)) if TK.match(t)]

rows = []
def add(kind, t_ms, coins, title, src, ann_id):
    for tk in dict.fromkeys(coins):
        rows.append(dict(kind=kind, t_known=pd.Timestamp(t_ms, unit="ms", tz="UTC"), ticker=tk, perp=perp_of(tk), title=title[:140], src=src, ann=ann_id))

for x in A:
    t, ti, i = x["releaseDate"], x["title"], x["id"]
    if re.match(r"^Binance (Will )?Delists? ", ti) and not re.search(r"Margin|Futures|Alpha|Spot Grid|Trading Pairs?|Pairs?\b", ti):
        body = re.sub(r"^Binance (Will )?Delists? ", "", ti)
        body = re.sub(r"\s+on\s+\d{4}[-/]\d{2}[-/]\d{2}.*$", "", body)
        add("DELIST_SPOT", t, tickers_list(body), ti, "binance", i)
    elif re.search(r"Futures Will Delist", ti) and not re.search(r"Coin-Margined|COIN-M", ti, re.I):
        coins = [m[:-4] for m in re.findall(r"\b([A-Z0-9]{2,15}USDT)\b", ti)]
        coins += re.findall(r"USDT-Margined ([A-Z0-9]{2,12}) (?:Perpetual|Contract)", ti)
        coins += re.findall(r"Delist ([A-Z0-9]{2,12}) USDT-Margined", ti)
        coins += [c for m in re.findall(r"Delist (.+?) USDT-Margined Contracts", ti) for c in re.split(r"\s*(?:,|&|and)\s*", m) if TK.match(c)]
        add("DELIST_PERP", t, coins, ti, "binance", i)
    elif re.search(r"Monitoring Tag", ti) and re.search(r"Extend|Add|Apply|Include", ti) and not re.search(r"Introducing|Remove the Monitoring", ti):
        body = re.split(r"Include", ti, maxsplit=1)[-1]
        body = re.split(r"\s+on\s+\d{4}|,\s*and Remove|, and Remove", body)[0]
        add("MONITOR", t, tickers_list(body), ti, "binance", i)
    elif re.match(r"^Binance (Will )?Lists? ", ti) and not re.search(r"Trading Pair|Leveraged|Market$|Futures|Margin|Perpetual|Tokenized|Stocks", ti):
        body = re.sub(r"^Binance (Will )?Lists? ", "", ti)
        add("LIST_SPOT", t, tickers_list(body), ti, "binance", i)

# Upbit: first KRW-market notice per ticker (postponement/change notices skipped)
seen = set()
for x in sorted(json.loads((D / "upbit_trade_notices.json").read_text()), key=lambda x: x["first_listed_at"]):
    ti = x["title"]
    if not (("KRW" in ti or "원화" in ti) and ("추가" in ti or "신규 상장" in ti or "신규 거래지원" in ti)):
        continue
    if re.search(r"연기|변경|취소|연장|종료", ti):
        continue
    if re.search(r"BTC, USDT 마켓|BTC 마켓|USDT 마켓", ti) and not re.search(r"KRW|원화", ti):
        continue
    m = re.findall(r"\(([^()]+)\)", ti) or [ti]
    last = m[-1] if re.search(r"[A-Z]{2,}", m[-1]) and not re.search(r"마켓", m[-1]) else m[0]
    cands = []
    for part in last.split(","):
        toks = re.findall(r"\b([A-Z][A-Z0-9]{1,11})\b", part.strip())
        if toks:
            cands.append(toks[-1])
    cands = [c for c in cands if c not in seen]
    seen.update(cands)
    t = pd.Timestamp(x["first_listed_at"]).tz_convert("UTC")
    add("UPBIT_KRW", int(t.value // 10**6), cands, ti, "upbit", x["id"])

# REMOVE_SPOT: "Notice of Removal of (Spot) Trading Pairs - <date>" names pairs in its body (body endpoint answers 429 to a
# plain client, not retried with a disguise). Classified from the spot archive instead: a coin whose USDT spot pair ends
# its last bar (before the cut, and at least 3 days before it) within 14 days after the notice has had its USDT pair removed.
# shortcut: a pair that stopped for another reason in that window is also caught; the coin must have a perp.
import numpy as np
removal = [x for x in A if re.match(r"^Notice of Removal of (Spot )?Trading Pairs?|^Notice of Removal of [A-Z0-9]+/", x["title"])
           and "Margin" not in x["title"] and x["releaseDate"] < L.CUT.value // 10**6]
spot_last = {}
for f in (L.CACHE / "spot_1d").glob("*USDT.parquet"):
    try:
        d = L._read(f)
    except Exception:
        continue
    if d is not None and d.index[-1] < L.CUT - pd.Timedelta("3D") and perp_of(f.stem[:-4]):
        spot_last[f.stem[:-4]] = d.index[-1]
done = {(r["ticker"]) for r in rows if r["kind"] in ("DELIST_SPOT",) and r["perp"]}
for x in removal:
    t = pd.Timestamp(x["releaseDate"], unit="ms", tz="UTC")
    coins = [tk for tk, last in spot_last.items() if t.normalize() <= last <= t.normalize() + pd.Timedelta("14D")]
    add("REMOVE_SPOT", x["releaseDate"], coins, x["title"], "binance", x["id"])

E = pd.DataFrame(rows)
E["year"] = E["t_known"].dt.year
E["split"] = pd.cut(E["t_known"], [pd.Timestamp("1990-01-01", tz="UTC"), pd.Timestamp("2023-04-01", tz="UTC"),
                                   pd.Timestamp("2023-05-01", tz="UTC"), pd.Timestamp("2024-07-01", tz="UTC"),
                                   pd.Timestamp("2100-01-01", tz="UTC")], right=False,
                    labels=["train", "gap", "valid", "holdout"]).astype(str)
# perp first candle / last candle from bars < CUT only
first, last = {}, {}
for p in sorted(set(E["perp"].dropna())):
    b = L.load_perp(p, "1h")
    first[p] = None if b is None else b.index[0]
    last[p] = None if b is None else b.index[-1]
E["perp_first"] = E["perp"].map(first)
E["perp_last"] = E["perp"].map(last)
E["has_perp_at_event"] = E["perp_first"].notna() & (E["perp_first"] < E["t_known"]) & E["perp"].notna()
E.to_parquet(OUT / "events.parquet")
t = E.groupby(["kind", "split"]).size().unstack(fill_value=0)
print("ALL parsed rows (coin x announcement)\n", t.to_string())
P = E[E["has_perp_at_event"]]
print("\nwith a Binance USDT-M perp already trading at announcement\n", P.groupby(["kind", "split"]).size().unstack(fill_value=0).to_string())
print("\nby year (with perp)\n", P.groupby(["kind", "year"]).size().unstack(fill_value=0).to_string())
