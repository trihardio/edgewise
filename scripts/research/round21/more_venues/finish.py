"""Writes trials.csv (every version tried, with its number) and the returns file of the capped carry book."""
import csv, re
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; rows = []
cagr = lambda x: round(100 * (float((1 + x).prod()) ** (365 / len(x)) - 1), 2)
for p in sorted(D.glob("c_*.pkl")):                                                      # part 1: 72 settings a set of venues, whole period, and the yearly chain
    z = pd.read_pickle(p); n = p.stem[2:]
    for k in z["G"]: rows.append(("carry", n, "|".join(str(v) for v in k), cagr(z["G"][k]["2021":]), "a year 2021-26, %, setting fixed"))
    rows.append(("carry", n, "yearly choice", cagr(z["r"]), "a year 2021-26, %, rolling chain"))
for f, lab in (("p3_caps", "lean with a cap per coin"), ("p3_wide", "lean on more coins and OKX (average of 243 versions)"), ("p3_gate", "lean on Gate prices (average of 243 versions)")):
    t = (D / f"{f}.txt").read_text() if (D / f"{f}.txt").exists() else ""
    for l in t.splitlines():
        m = re.match(r"\s*(.+?)\s+(-?[\d.]+) sh\s+(-?[\d.]+) dd", l)
        if m: rows.append((lab, m[1].strip(), "", float(m[2]), "a year, %"))
for f in ("p3_final", "p3_check", "p3_listed", "p3_three"):                              # each line with an average stands for 243 versions
    for l in (D / f"{f}.txt").read_text().splitlines():
        m = re.match(r"(.*?)\s*(?:average|avg)\s+(-?\d+\.\d) sh", l)
        if m: rows.append(("lean, venue sets and filters (average of 243 versions)", f"{f}: {m[1].strip()}", "", float(m[2]), "a year, %"))
z = pd.read_parquet(D / "p2_T.parquet")
for (th, fl), x in z.groupby(["th", "fl"]): rows.append(("venue gap, both at market, minute bars", f"gap {th}", {"o": "next open (not a real price on Bybit)", "c": "a minute later"}[fl], round(1e4 * float(x.pnl.mean() - .0021), 1), "bps a trade after fees"))
z = pd.read_parquet(D / "p2_M.parquet")
for (d, v, s), x in z.groupby(["d", "v", "s"]): rows.append(("venue gap, resting order hedged", f"{d} {v} {s}", "", round(1e4 * float(x.pnl.mean() - .00185), 1), "bps a trade after fees"))
z = pd.read_parquet(D / "p2_ticks.parquet")
for (l, th), x in z.groupby(["lag", "th"]): rows.append(("venue gap, single trades", f"gap {th}", f"{l} s late", round(1e4 * float(x.net.mean()), 1), "bps a trade after costs"))
for i in range(72): rows.append(("lean, gain cap neighbours", f"grid cell {i}", "p3_luck.txt has the tables", "", ""))
with open(H / "trials.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(["family", "variant", "setting", "result", "unit"]); w.writerows(rows)
print("rows in trials.csv", len(rows), pd.Series([r[0] for r in rows]).value_counts().to_dict(), "| the averages of 243 lean versions stand for", 243 * sum("243" in r[0] for r in rows), "books")
for n in ("old", "old_binfree"):
    r = pd.read_pickle(D / f"c_{n}.pkl")["r"]; r.index = r.index.strftime("%Y-%m-%d"); r.rename("ret").rename_axis("date").to_csv(H / f"returns_carry_{'third_per_exchange' if n != 'old' else 'no_cap'}.csv")
a, b = (pd.read_pickle(D / f"c_{n}.pkl")["r"] for n in ("old_binfree", "old")); d = a - b; w = d.resample("W").sum()
print("capped less uncapped, % a year by year", (d.groupby(d.index.year).sum() * 100).round(2).to_dict(), "weekly t", round(float(w.mean() / w.std() * len(w) ** .5), 2), "correlation", round(float(a.corr(b)), 2), "| capped without 2021:", cagr(a["2022":]), "without its best year", cagr(a[a.index.year != 2021]))
A = pd.read_parquet(D / "p3_listed.parquet"); r = pd.read_csv(H / "returns_lean_okx_listed.csv", parse_dates=["date"]).set_index("date").ret; b = A["BG|none"].reindex(r.index); w = r.resample("W").sum()
print("chosen lean: weekly t", round(float(w.mean() / w.std() * len(w) ** .5), 2), "weeks", len(w), "| with the paper book's average: correlation", round(float(r.corr(b)), 2), "| December", round(100 * float((1 + r["2026-12":]).prod() - 1), 1), "| quarters", {str(k): round(100 * float((1 + g).prod() - 1), 1) for k, g in r.groupby(r.index.to_period("Q"))}, "| days won", round(100 * float((r > 0).mean())))
z = np.random.default_rng(0); x = r.to_numpy(); print("chance of losing half in a year at 1x, 2x, 3x", [round(float(np.mean([np.cumprod(1 + k * x[(z.integers(0, len(x) - 10, 37)[:, None] + np.arange(10)).ravel()[:365]]).min() < .5 for _ in range(2000)])), 3) for k in (1, 2, 3)], "| 2x and 3x a year", [cagr(k * r) for k in (2, 3)], "worst fall", [round(100 * float((1 - (1 + k * r).cumprod() / (1 + k * r).cumprod().cummax()).max()), 1) for k in (1, 2, 3)])
