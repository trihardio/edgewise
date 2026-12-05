"""Step 1: list every protocol with a >= 2% cliff (of unlocked supply) before 2024-07-01 and its ticker candidates among
Binance USDT-M perps, with the perp's first and last traded day before the cut. Output is for a HAND check
(mapping.json is written by hand from it). Schedule and bar dates only; no returns.

  .venv/bin/python -I scripts/research/round8/unlock-cliffs/map_candidates.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

cg = json.loads((lib.EM / "cg_list.json").read_text())
cg_sym = {c["id"]: c["symbol"].upper() for c in cg}
cg_name = {c["id"]: c["name"] for c in cg}
perps = set(json.loads((lib.BV / "perp_coin_symbols.json").read_text()))

rows = []
for p in lib.protocols():
    big = [r for r in lib.coin_days(p) if r["pct"] is not None and r["pct"] >= 2 and r["day"] * 86400 >= 1567296000]
    if not big:
        continue
    base = cg_sym.get(p["gecko"]) if p["gecko"] else None
    cand = [s for s in (f"{base}USDT", f"1000{base}USDT", f"1000000{base}USDT", f"1M{base}USDT") if base and s in perps]
    span = []
    for s in cand:
        d = lib.perp_daily(s)
        span.append(f"{s}:{d.index[0]:%Y-%m-%d}..{d.index[-1]:%Y-%m-%d}" if d is not None else f"{s}:no-bars<cut")
    rows.append({"slug": p["slug"], "name": p["name"], "gecko": p["gecko"], "cg_name": cg_name.get(p["gecko"]),
                 "ticker": base, "cand": span, "n2": len(big),
                 "first": min(r["day"] for r in big), "last": max(r["day"] for r in big)})
import datetime as dt  # noqa: E402
f = lib.OUT / "map_candidates.tsv"
with f.open("w") as fh:
    fh.write("slug\tname\tgecko\tcg_name\tticker\tn_cliffs_ge2\tfirst\tlast\tperp_candidates\n")
    for r in sorted(rows, key=lambda r: (not r["cand"], r["slug"])):
        d0 = dt.datetime.utcfromtimestamp(r["first"] * 86400).date()
        d1 = dt.datetime.utcfromtimestamp(r["last"] * 86400).date()
        fh.write(f"{r['slug']}\t{r['name']}\t{r['gecko']}\t{r['cg_name']}\t{r['ticker']}\t{r['n2']}\t{d0}\t{d1}\t{' '.join(r['cand'])}\n")
print(len(rows), "protocols with a >=2% cliff since 2019-09;", sum(bool(r["cand"]) for r in rows), "with a ticker candidate;", f)
