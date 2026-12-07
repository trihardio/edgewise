"""Crypto round 11, family `listing_structure`: one row per Binance spot USDT listing with the structural features the
versions filter on. No price return is computed here.

Features (each is known by the parent's earliest entry, the open of day 11 after the spot listing):
  * first      day of the pair's first spot daily bar (the live `listing_age()` clock, expr._spot_start)
  * qv0        quote volume (USDT) of that first spot day; qv0_6 = days 0..6 summed (bars dated first .. first+6)
  * fl         qv0 / qv0_6, the day-0 share of week-one turnover ("front-loading"; known at the close of day 6)
  * fl_pct, qv0_pct   point-in-time percentile: share of the 60 most recent EARLIER listings (first day strictly
               before) with a lower value; NaN with fewer than 20 earlier listings with a value
  * type flags from the cached Binance "New Cryptocurrency Listing" titles (data/cache/news_events/binance_cat48.json):
               an announcement counts for a listing when its ticker in brackets is the coin and it was published from
               45 days before to 3 days after the first spot day. airdrop = Launchpool / Megadrop / HODLer Airdrops;
               primary = airdrop or Launchpad, Seed Tag, Innovation Zone, Pre-Market, Alpha; plain = matched, not primary
  * float0, fdv0  DefiLlama emissions (round 8 hand-checked map only): documented unlocked supply at the start of the
               first spot day / max supply; FDV = day-0 close x max supply. The schedule is TODAY's file (hindsight on
               what was documented), and coins outside the map stay NaN (no guess).

  .venv/bin/python -I scripts/research/crypto_round11/listing_structure/features.py design|holdout
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import crypto_pit_data as pit  # noqa: E402

OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "listing_structure"
CUTS = {"design": pd.Timestamp("2024-07-01", tz="UTC"), "holdout": pd.Timestamp("2026-11-01", tz="UTC")}
MIN_PRIOR, ROLL = 20, 60
AIRDROP = r"Launchpool|Megadrop|HODLer"
PRIMARY = AIRDROP + r"|Launchpad|Seed Tag|Innovation Zone|Pre-Market|Alpha"
LISTING = r"Will List|Lists |Launchpool|Launchpad|Megadrop|HODLer|Pre-Market|Alpha|Innovation Zone|Seed Tag|Will Open Trading|Introducing"
NOT_SPOT = r"Futures|Margin|Perpetual|Convert|Earn|Delist|Removal"


def spot_rows(cut: pd.Timestamp) -> pd.DataFrame:
    rows = []
    for f in sorted((pit.CACHE / "spot_1d").glob("*.parquet")):
        s = f.stem
        if not pit.is_coin(s):
            continue
        d = pd.read_parquet(f, columns=["close", "quote_volume"])
        d = d[d.index < cut]
        assert d.empty or d.index.max() < cut
        if d.empty or (s[:-4].endswith("B") and d.index[0] >= pit.TOKENIZED_FROM):  # tokenized stocks (round 7 rule)
            continue
        first = d.index[0].normalize()
        wk = d[d.index < first + pd.Timedelta(days=7)]
        full = bool(d.index.max() >= first + pd.Timedelta(days=6))  # day 6 closed before the cut
        q0, q6 = float(d["quote_volume"].iloc[0]), float(wk["quote_volume"].sum())
        rows.append({"pair": s, "base": s[:-4], "first": first, "qv0": q0, "close0": float(d["close"].iloc[0]),
                     "qv0_6": q6 if full else np.nan, "fl": q0 / q6 if full and q6 > 0 else np.nan})
    return pd.DataFrame(rows).sort_values("first").reset_index(drop=True)


def pit_pct(first: pd.Series, val: pd.Series) -> np.ndarray:
    """Share of the ROLL most recent earlier listings (first day strictly before, with a value) whose value is lower;
    NaN under MIN_PRIOR of them. Rolling, because day-0 dollar volume trends up over the years (an all-history rank
    put 98% of the parent's coins above the 40th percentile)."""
    f, v = first.to_numpy(), val.to_numpy(float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if not np.isfinite(v[i]):
            continue
        prior = v[np.flatnonzero((f < f[i]) & np.isfinite(v))[-ROLL:]]
        if len(prior) >= MIN_PRIOR:
            out[i] = float((prior < v[i]).mean())
    return out


def types(L: pd.DataFrame, cut: pd.Timestamp) -> pd.DataFrame:
    a = pd.DataFrame(json.loads((ROOT / "data" / "cache" / "news_events" / "binance_cat48.json").read_text()))
    a["t"] = pd.to_datetime(a["releaseDate"], unit="ms", utc=True)
    # a type keyword always counts (HODLer titles say "Simple Earn"); other titles must read as a spot listing
    a = a[(a["t"] < cut) & (a["title"].str.contains(PRIMARY)
                            | (a["title"].str.contains(LISTING) & ~a["title"].str.contains(NOT_SPOT)))]
    by: dict[str, list[tuple[pd.Timestamp, str]]] = {}
    for t, title in zip(a["t"], a["title"]):
        for tk in set(re.findall(r"\(([A-Z0-9]{2,15})\)", title)):
            by.setdefault(tk, []).append((t, title))
    rows = []
    for base, first in zip(L["base"], L["first"]):
        hits = [ti for t, ti in by.get(base, []) if first - pd.Timedelta(days=45) <= t <= first + pd.Timedelta(days=3)]
        txt = " | ".join(hits)
        air, prim = bool(re.search(AIRDROP, txt)), bool(re.search(PRIMARY, txt))
        rows.append({"n_ann": len(hits), "airdrop": air, "primary": prim,
                     "ltype": "airdrop" if air else ("primary_other" if prim else ("plain" if hits else "none")),
                     "titles": txt[:400]})
    return pd.DataFrame(rows, index=L.index)


def defillama(L: pd.DataFrame, cut: pd.Timestamp) -> pd.DataFrame:
    spec = importlib.util.spec_from_file_location("r8u", ROOT / "scripts/research/round8/unlock-cliffs/lib.py")
    r8 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r8)
    em = ROOT / "data" / "cache" / "defillama_emissions"
    base_of = {}
    for ln in (ROOT / "scripts/research/round8/unlock-cliffs/mapping.tsv").read_text().splitlines():
        if ln and not ln.startswith(("#", "slug\t")):
            slug, _g, perp = ln.split("\t")[:3]
            b = perp.removesuffix("USDT")
            for pre in ("1000000", "1000", "1M"):
                if b.startswith(pre) and len(b) > len(pre):
                    b = b.removeprefix(pre)
                    break
            base_of[b] = slug
    out = []
    for base, first, c0 in zip(L["base"], L["first"], L["close0"]):
        slug = base_of.get(base)
        rec = {"dl_slug": slug, "float0": np.nan, "fdv0": np.nan}
        if slug:
            j = json.loads((em / f"{slug}.json").read_text())
            mx = float((j.get("supplyMetrics") or {}).get("maxSupply") or (j.get("metadata") or {}).get("total") or 0)
            p = r8.parse_protocol(em / f"{slug}.json", None)  # schedule as documented today (no date guard needed:
            day = int(first.timestamp()) // r8.DAY            # only the state at the listing day is read)
            if p is not None and mx > 0 and len(p["ts"]) and p["ts"][0] <= day * r8.DAY:
                rec["float0"] = r8.cum_before(p, day) / mx
                rec["fdv0"] = c0 * mx
        out.append(rec)
    return pd.DataFrame(out, index=L.index)


def build(part: str) -> pd.DataFrame:
    cut = CUTS[part]
    L = spot_rows(cut)
    L["fl_pct"] = pit_pct(L["first"], L["fl"])
    L["qv0_pct"] = pit_pct(L["first"], L["qv0"])
    L = pd.concat([L, types(L, cut), defillama(L, cut)], axis=1)
    perps = {f.stem for f in (pit.CACHE / "perp_1h").glob("*.parquet")}
    L["perp"] = [pit.perp_of(s, perps) for s in L["pair"]]
    L.to_parquet(OUT / f"listings_{part}.parquet")
    return L


if __name__ == "__main__":
    part = sys.argv[1]
    L = build(part)
    m = L[L["perp"].notna()]
    print(part, "listings", len(L), "with perp", len(m), "fl known", int(m["fl"].notna().sum()),
          "types", m["ltype"].value_counts().to_dict(), "float0 known", int(m["float0"].notna().sum()))
