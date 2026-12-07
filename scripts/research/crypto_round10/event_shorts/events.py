"""Step 1: the event list. Binance Monitoring Tag additions, spot delisting and USDT-M perp delisting announcements.

Source: Binance's own announcements. Catalog lists (releaseDate, ms UTC) cached by pump round 1 in
data/cache/news_events/binance_cat{48,49,161}.json; full bodies fetched by fetch_bodies.py into
data/cache/binance_announcements/<code>.json (publishDate equals the list's releaseDate, checked below).
Announcement URL: https://www.binance.com/en/support/announcement/<code>.

One row per (announcement, coin). Kept per coin: announcement time (UTC, ms), type, ticker, perp symbol, effective
time (delisting/settlement time from the body; tag date for tags), source URL, and whether the perp is tradable:
it has a traded 1h bar (quote volume > 0) in the 24 h before the announcement AND the entry bar (first 1h bar that
starts at least 5 minutes after the announcement) traded. Only the first Monitoring Tag per coin is an event;
later re-tags and tag removals are listed in tag_changes.csv. No price return is read here.

Exclusions (decided from titles/bodies, before any price was read): BUSD-margined and COIN-M contracts (BUSD
wind-down, not coin risk), index perps (DOTECO, FOOTBALL, BLUEBIRD, DEFI), stablecoins and wrapped tokens
(USDS, USDP, IDRT, SUSD, RENBTC), leveraged tokens, options, margin-only and pair-only removals, the MINA
technical suspension, delistings that support a rebrand/token swap (UTK 2026-04-14, IP 2026-06-25),
postponement notices (kept as notes).
"""
import json, re, sys, time
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import annlib

ROOT = annlib.ROOT
CACHE = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "crypto_round10" / "event_shorts"
OUT.mkdir(parents=True, exist_ok=True)
END = pd.Timestamp("2026-11-01", tz="UTC")           # brief: events up to 2026-10-31
CUT = pd.Timestamp("2025-01-01", tz="UTC")           # design < CUT <= holdout
EXTRA = ROOT / "data" / "cache" / "round10_event_shorts" / "perp_1h"   # coin perps the shared list dropped
PERPS = set(json.loads((CACHE / "perp_coin_symbols.json").read_text())) | {f.stem for f in EXTRA.glob("*.parquet")}


def perp_file(sym):
    f = CACHE / "perp_1h" / f"{sym}.parquet"
    return f if f.exists() else EXTRA / f"{sym}.parquet"
NOT_COIN = {"USDS", "USDP", "IDRT", "SUSD", "RENBTC", "DOTECO", "FOOTBALL", "BLUEBIRD", "DEFI"}
TK = re.compile(r"^[A-Z0-9]{1,15}$")
TIME = re.compile(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) \(UTC\)")


def split_tk(s):
    par = re.findall(r"\(([A-Z0-9]{2,15})\)", s)
    if par:
        return par
    return [t for t in (x.strip() for x in re.split(r",|&|\band\b", s)) if TK.match(t)]


def perp_candidates(tk):
    return [p for p in (f"{tk}USDT", f"1000{tk}USDT", f"1000000{tk}USDT", f"1M{tk}USDT") if p in PERPS]


def eff_times(text):
    return [pd.Timestamp(f"{d} {h}", tz="UTC") for d, h in TIME.findall(text)]


def classify(a):
    """-> list of (type, ticker or contract, effective time or None, note)."""
    ti, tx = a["title"], a["text"]
    rows = []
    if "Monitoring Tag" in ti or "Introducing Seed Tags & Monitoring Tags" in ti:
        if ti.startswith("Introducing Seed Tags"):
            blk = tx.split("applied to the following tokens", 1)[1].split("Binance will conduct", 1)[0]
            for tk in re.findall(r"\(([A-Z0-9]{2,15})\)", blk):
                rows.append(("tag", tk, None, "first tag batch"))
        m = re.search(r"Extend the Monitoring Tag to (?:Include )?(.+?)(?:,? and Remove|, Remove| on \d{4}-|$)", ti)
        if m:
            rows += [("tag", tk, None, "") for tk in split_tk(m.group(1))]
        m = re.search(r"Remove the Monitoring Tag for (.+?)(?:,? and Remove|, Remove|,? and the Seed| on \d{4}-|$)", ti)
        if m:
            rows += [("tag_remove", tk, None, "") for tk in split_tk(m.group(1))]
        return rows
    if re.search(r"Postponed", ti) or re.search(r"Suspend Trading on USDT-Margined MINA", ti):
        return [("note", ti, None, "postponement / technical suspension, not an event")]
    if re.search(r"FTT Margin Pairs, USDⓈ-M Futures", ti):
        return [("perp_delist", "FTTUSDT", eff_times(tx.split("FTTUSDT", 1)[1])[0], "")]
    if re.search(r"Futures Will Delist", ti):
        if re.search(r"COIN-M|Coin-Margined|BUSD", ti):
            return []
        if re.search(r"rebranding plan", tx):
            return [("note", ti, None, "excluded: perp delisted to support a rebrand")]
        # the settlement sentence(s): every XUSDT named before each "at <time> (UTC)"
        out, seen = [], set()
        for para in tx.split("\n"):
            if not re.search(r"settlement|delist", para, re.I) or "USDT" not in para:
                continue
            pos = 0
            for m in TIME.finditer(para):
                seg = para[pos:m.start()]
                bare = [x + "USDT" for x in re.findall(r"\b([A-Z0-9]{2,20}) [Pp]erpetual", seg) if not x.endswith("USDT") and x + "USDT" in PERPS]
                for c in re.findall(r"\b([A-Z0-9]{2,20}USDT)\b", seg) + bare:
                    if c not in seen:
                        seen.add(c); out.append(("perp_delist", c, pd.Timestamp(f"{m.group(1)} {m.group(2)}", tz="UTC"), ""))
                pos = m.end()
            if out:
                break
        if not out:  # list format: "<date> <time> (UTC): USDⓈ-M XUSDT Perpetual Contract", first block only
            blk = tx.split("not allowed to open", 1)[0]
            for d, hm, rest in re.findall(r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) \(UTC\):?\s*(.*)$", blk, re.M):
                for c in re.findall(r"\b([A-Z0-9]{1,20}USDT)\b", rest):
                    if c not in seen:
                        seen.add(c); out.append(("perp_delist", c, pd.Timestamp(f"{d} {hm}", tz="UTC"), "list format"))
        if not out:  # old titles: "Delist TLM and ICP USDT-Margined Contracts"
            for c in split_tk(re.sub(r"USDT-Margined|USDⓈ-M|Perpetual|Futures|Contracts?|Will Delist|Binance", " ", ti)):
                c = c if c.endswith("USDT") else c + "USDT"
                if c not in seen:
                    seen.add(c); ts = eff_times(tx); out.append(("perp_delist", c, ts[0] if ts else None, "title-parsed"))
        return out
    if re.search(r"Rebranding|Margin Pairs and|Options|Leveraged|ZAR Trading|Stablecoin Trading", ti):
        return [("note", ti, None, "excluded: not a coin delisting / rebrand")]
    m = re.search(r"(?:Binance (?:Will )?Delists? |Vote to Delist Results and Will Delist )(.+?)(?: on \d{4}[-/]\d{2}[-/]\d{2}.*| Token)?$", ti)
    if m:
        ts = eff_times(tx)
        tks = split_tk(m.group(1))
        rows = [("spot_delist", tk, ts[0] if ts else None, "") for tk in tks]
        # a spot notice may also delist the USDT-M perps: "Binance Futures will close all positions and conduct an
        # automatic settlement on the <XUSDT ... | contracts of the aforementioned tokens> at <time> (UTC)"
        c = re.search(r"Futures will close all positions[^\n]*?settlement on (.+?) at (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) \(UTC\)", tx)
        if c:
            eff = pd.Timestamp(f"{c.group(2)} {c.group(3)}", tz="UTC")
            named = re.findall(r"\b([A-Z0-9]{1,20}USDT)\b", c.group(1))
            if named:
                rows += [("perp_delist", x, eff, "in spot notice") for x in named]
            elif re.search(r"aforementioned|above", c.group(1)) and not re.search(r"Coin-M|COIN-M", c.group(1)):
                rows += [("perp_delist", tk, eff, "in spot notice, all named tokens") for tk in tks]
        return rows
    return [("note", ti, None, "unclassified")]


def perp_bars(sym, _c={}):
    if sym not in _c:
        f = perp_file(sym)
        _c[sym] = None
        if f.exists():
            d = pd.read_parquet(f, columns=["quote_volume"])
            _c[sym] = d.index[d["quote_volume"] > 0]
    return _c[sym]


def entry_hour(t):
    """Open time of the first 1h bar that starts at least 5 minutes after t."""
    return (t + pd.Timedelta(minutes=5)).ceil("h")


def tradable(sym, t):
    ix = perp_bars(sym) if sym else None
    if ix is None or len(ix) == 0:
        return False
    e = entry_hour(t)
    before = ix[(ix >= t.floor("h") - pd.Timedelta(hours=24)) & (ix < t.floor("h"))]
    return len(before) > 0 and bool((ix == e).any())


def build():
    arts = [annlib.article(f.stem) for f in sorted(annlib.ANN.glob("*.json"))]
    lst = {}
    for c in (48, 49, 161):
        for x in json.loads((ROOT / "data/cache/news_events" / f"binance_cat{c}.json").read_text()):
            lst[x["code"]] = x["releaseDate"]
    rows, notes = [], []
    for a in sorted(arts, key=lambda a: a["publish_ms"]):
        # list releaseDate and detail publishDate differ by <= 36 s on 15 of 130 articles: take the later one
        assert abs(lst[a["code"]] - a["publish_ms"]) < 60_000, ("list/detail time differ", a["code"])
        t = pd.Timestamp(max(lst[a["code"]], a["publish_ms"]), unit="ms", tz="UTC")
        url = f"https://www.binance.com/en/support/announcement/{a['code']}"
        for typ, tk, eff, note in classify(a):
            if typ == "note":
                notes.append(dict(t=t, title=a["title"], note=note, url=url)); continue
            if typ == "perp_delist" and tk.endswith("USDT"):
                perp, ticker = (tk if tk in PERPS else None), re.sub(r"^(1000000|1000|1M)", "", tk[:-4])
            else:
                ticker = tk
                cands = perp_candidates(tk)
                live = [p for p in cands if tradable(p, t)]
                perp = (live or cands or [None])[0]
                if note == "in spot notice, all named tokens" and not live:
                    continue  # "contracts of the aforementioned tokens" covers only tokens that have a live perp
            if eff is None and typ != "tag":  # old notices: "at 2020/07/20 02:00 AM (UTC)" -> date from the title
                dm = re.search(r"(\d{4})[-/](\d{2})[-/](\d{2})", a["title"]) or re.search(r"(\d{4})[-/](\d{2})[-/](\d{2})", a["text"])
                eff = pd.Timestamp(f"{dm.group(1)}-{dm.group(2)}-{dm.group(3)}", tz="UTC") if dm else None
                note = (note + " eff=date only").strip()
            rows.append(dict(t=t, type=typ, ticker=ticker, perp=perp, eff=eff if eff is not None else (t if typ == "tag" else None),
                             note=note, title=a["title"], code=a["code"], url=url))
    ev = pd.DataFrame(rows)
    ev = ev[(ev.t < END) & ~ev.ticker.isin(NOT_COIN) & ~ev.perp.fillna("").str[:-4].isin(NOT_COIN)].copy()
    ev = ev.drop_duplicates(["t", "type", "ticker"])
    # tags: keep the first tag per coin; later re-tags and removals go to tag_changes
    tags = ev[ev.type.isin(["tag", "tag_remove"])].sort_values("t")
    first = ev[ev.type == "tag"].sort_values("t").drop_duplicates("ticker")
    retag = ev[(ev.type == "tag") & ~ev.index.isin(first.index)]
    tags.assign(first_tag=tags.index.isin(first.index)).to_csv(OUT / "tag_changes.csv", index=False)
    ev = pd.concat([ev[ev.type.isin(["spot_delist", "perp_delist"])], first]).sort_values(["t", "ticker"])
    ev["tradable"] = [tradable(p, t) for p, t in zip(ev.perp, ev.t)]
    ev["entry"] = ev.t.map(entry_hour)
    ev["design"] = ev.t < CUT
    ev["day"] = ev.t.dt.floor("D")
    ev.to_csv(OUT / "events.csv", index=False)
    pd.DataFrame(notes).to_csv(OUT / "event_notes.csv", index=False)
    return ev, retag


if __name__ == "__main__":
    ev, retag = build()
    ev["year"] = ev.t.dt.year
    g = ev.groupby(["type", "year"]).agg(coins=("ticker", "size"), anns=("code", "nunique"), days=("day", "nunique"),
                                         tradable=("tradable", "sum"),
                                         trad_days=("day", lambda s: s[ev.loc[s.index, "tradable"]].nunique()))
    print(g.to_string())
    print("re-tags dropped:", list(retag.ticker))
