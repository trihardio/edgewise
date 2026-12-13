"""Round 15 W3 step 1: event lists for every family. Titles, timestamps and perp first-trade times only; no return is read.

Sources (all free, already cached unless stated):
  Binance CMS catalog lists data/cache/news_events/binance_cat{48,49,161}.json (releaseDate in ms), live delisting
  parser src/edgewise/data/binance_notices.py (read offline, fetch=False), round 10 tag table, round 11 Upbit table,
  perp first traded 1h bar (data/perp_first_1h.json, from the shared 1h caches), Binance spot first daily bar.
Families (PREREG.md): A delisting notices (frozen rule timing); F1 perp launch on a coin already on Binance spot;
F2 Binance spot listing of a coin that already has a Binance perp; F3 Upbit KRW listing / caution of a coin with a
Binance perp; F4 Monitoring / Seed tag changes; F5 HODLer / Launchpool / Megadrop notices of a coin with a perp.
  .venv/bin/python -I scripts/research/round15/w3_events/events.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
DATA = HERE / "data"
NEWS = ROOT / "data" / "cache" / "news_events"
CUT = pd.Timestamp("2023-01-01", tz="UTC")            # design < CUT <= validation (brief, fixed)
LAST = pd.Timestamp("2026-12-11", tz="UTC")           # 1m archive is complete to 2026-12-12; a 24h hold needs a day
NOT_COIN = {"USDS", "USDP", "IDRT", "SUSD", "RENBTC", "DOTECO", "FOOTBALL", "BLUEBIRD", "DEFI", "USDC", "FDUSD",
            "TUSD", "BUSD", "DAI", "USD1", "EUR", "PAXG", "XAUT", "BTCDOM", "USDE", "RLUSD", "USTC"}

FIRST = {k: pd.Timestamp(v) for k, v in json.loads((DATA / "perp_first_1h.json").read_text()).items()}


def perp_of(tk: str) -> str | None:
    for p in (f"{tk}USDT", f"1000{tk}USDT", f"1000000{tk}USDT", f"1M{tk}USDT"):
        if p in FIRST:
            return p
    return None


def base_of(perp: str) -> str:
    return re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", perp.removesuffix("USDT"))


def spot_first(tk: str) -> pd.Timestamp | None:
    for d in ("spot_1d", "spot_1h"):
        f = ROOT / "data" / "cache" / "binance_vision" / d / f"{tk}USDT.parquet"
        if f.exists():
            x = pd.read_parquet(f, columns=["quote_volume"])
            x = x[x.quote_volume > 0]
            if len(x):
                return x.index[0]
    return None


def catalog() -> pd.DataFrame:
    rows = []
    for c in (48, 49, 161):
        for a in json.loads((NEWS / f"binance_cat{c}.json").read_text()):
            rows.append(dict(cat=c, t=pd.Timestamp(int(a["releaseDate"]), unit="ms", tz="UTC"), title=a["title"],
                             code=a["code"]))
    return pd.DataFrame(rows).drop_duplicates("code").sort_values("t").reset_index(drop=True)


def row(fam, t, tk, perp, kind, title="", url=""):
    return dict(fam=fam, t=t, coin=tk, perp=perp, kind=kind, split="design" if t < CUT else "validation",
                title=title[:160], url=url)


def fam_a() -> list[dict]:
    from edgewise.data import binance_notices as bn   # the bot's own parser, offline
    out = []
    for c, ts in bn.delistings(fetch=False).items():
        p = perp_of(c)
        for t in ts:
            t = pd.Timestamp(t, unit="s", tz="UTC")
            if p and FIRST[p] < t - pd.Timedelta(days=2):
                out.append(row("A", t, c, p, "delist"))
    return out


TK_PAREN = re.compile(r"\(([A-Z0-9]{2,15})\)")


def fam_f1(cat: pd.DataFrame) -> list[dict]:
    """Perp launch: first traded 1h bar of a coin perp, the coin on Binance spot >= 7 days before, a 'Futures Will
    Launch' notice naming the contract in the 7 days before the first bar (proves a launch, not a cache start)."""
    la = cat[cat.title.str.contains(r"Futures Will Launch|Futures Will List|Will Launch USD", regex=True)]
    out = []
    for p, t1 in FIRST.items():
        if t1 < pd.Timestamp("2020-02-01", tz="UTC") or t1 > LAST:
            continue
        b = base_of(p)
        if b in NOT_COIN:
            continue
        sf = spot_first(b)
        if sf is None or sf > t1 - pd.Timedelta(days=7):
            continue
        name = p.removesuffix("USDT")
        w = la[(la.t <= t1 + pd.Timedelta(hours=1)) & (la.t >= t1 - pd.Timedelta(days=7))]
        hit = w[w.title.str.contains(rf"\b(?:{re.escape(name)}|{re.escape(b)})(?:USDT)?\b", regex=True)]
        if hit.empty:
            continue
        out.append(row("F1", t1, b, p, "launch", hit.title.iloc[-1], hit.code.iloc[-1]) | {"ann_t": hit.t.iloc[-1]})
    return out


def fam_f2(cat: pd.DataFrame) -> list[dict]:
    li = cat[(cat.cat == 48) & cat.title.str.contains(r"^Binance (?:Will List|Lists)\b", regex=True)]
    out = []
    for _, a in li.iterrows():
        for tk in TK_PAREN.findall(a.title):
            p = perp_of(tk)
            if tk in NOT_COIN or not p or FIRST[p] > a.t - pd.Timedelta(days=1) or a.t > LAST:
                continue
            out.append(row("F2", a.t, tk, p, "spot_list", a.title, a.code))
    return out


def fam_f3() -> list[dict]:
    e = pd.read_csv(ROOT / "data/results/research/crypto_round11/korean_notices/events.csv", parse_dates=["t"])
    e = e[e.type.isin(["LIST_KRW", "CAUTION"]) & e.perp.notna()]
    out = []
    for _, r in e.iterrows():
        if r.perp in FIRST and FIRST[r.perp] < r.t - pd.Timedelta(days=1) and r.t <= LAST:
            out.append(row("F3", r.t, r.ticker, r.perp, r.type, str(r.title), str(r.url)))
    return out


def fam_f4(cat: pd.DataFrame) -> list[dict]:
    out = []
    tc = pd.read_csv(ROOT / "data/results/research/crypto_round10/event_shorts/tag_changes.csv", parse_dates=["t"])
    for _, r in tc.iterrows():
        p = perp_of(str(r.ticker))
        if p and FIRST[p] < r.t - pd.Timedelta(days=1) and r.t <= LAST:
            kind = "tag_add_first" if (r.type == "tag" and bool(r.first_tag)) else ("tag_add_again" if r.type == "tag" else "tag_remove")
            out.append(row("F4", r.t, r.ticker, p, kind, str(r.title), str(r.url)))
    seed = cat[cat.title.str.contains(r"Remove the Seed Tag", regex=True)]
    for _, a in seed.iterrows():
        m = re.search(r"Remove the Seed Tag (?:for|from) (.+?)(?: on \d{4}-|$)", a.title)
        for tk in (re.split(r",|&|\band\b", m.group(1)) if m else []):
            tk = tk.strip()
            p = perp_of(tk) if re.fullmatch(r"[A-Z0-9]{2,15}", tk) else None
            if p and FIRST[p] < a.t - pd.Timedelta(days=1) and a.t <= LAST:
                out.append(row("F4", a.t, tk, p, "seed_remove", a.title, a.code))
    return out


def fam_f5(cat: pd.DataFrame) -> list[dict]:
    hp = cat[cat.title.str.contains(r"HODLer Airdrop|Launchpool|Megadrop", regex=True)]
    out = []
    for _, a in hp.iterrows():
        for tk in TK_PAREN.findall(a.title):
            p = perp_of(tk)
            if p and FIRST[p] < a.t - pd.Timedelta(days=1) and a.t <= LAST and tk not in NOT_COIN:
                out.append(row("F5", a.t, tk, p, "hodler_pool", a.title, a.code))
    return out


def main():
    cat = catalog()
    ev = pd.DataFrame(fam_a() + fam_f1(cat) + fam_f2(cat) + fam_f3() + fam_f4(cat) + fam_f5(cat))
    ev = ev.drop_duplicates(["fam", "kind", "perp", "t"]).sort_values(["fam", "t"]).reset_index(drop=True)
    ev["day"] = ev.t.dt.floor("D")
    ev.to_csv(DATA / "events.csv", index=False)
    g = ev.groupby(["fam", "kind", "split"]).agg(n=("perp", "size"), days=("day", "nunique")).unstack("split").fillna(0)
    print(g.astype(int).to_string())


if __name__ == "__main__":
    main()
