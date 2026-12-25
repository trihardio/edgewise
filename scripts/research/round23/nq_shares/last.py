"""Planned at double costs with and without the day half on top; green days; trials.csv."""
from port import *
from pathlib import Path
L = Path(__file__).parent; R, R2, T, D = M.data(); out = []
for E in ("13500", "100000"):
    for a, acc in ACC.items():
        if E == "100000" and a != "aggressive": continue
        w, m = plain_alloc(R, 2027, M.N6, *acc); f = pd.read_csv(M.R22 / "review_us_books_2/returns_filing_drift_fresh_hedged_rebuilt.csv"); v = pd.Series(np.load(M.R22 / "review_us_books_2/data/fd1.npz")["l_vL"][-len(f):], pd.to_datetime(f.iloc[:, 0])); used = w["engineA"] / m["us"] * .9 + w[M.FN] / m["us"] * v * .8
        fs = []
        for z in ("", "_x2"):
            x = pd.read_csv(L / f"data/r_day_{E}{z}.csv", index_col=0, parse_dates=True).ret; x = x * ((1 - used) / .3).clip(0, 1).reindex(x.index).ffill().fillna(1.); x.index.name = "date"; p = L / f"data/tmp_last{z}.csv"; x.rename("ret").to_csv(p); fs.append(p)
        R, R2, T, D = add(R, R2, T, D, "top", *fs, True); wt = w.copy(); wt["top"] = m["us"]
        for n, q in (("six", w), ("six + day half on top", wt)):
            g = M.forward(D, T, q, m, acc[2], green=True); d = M.forward(D, T, q, m, acc[2], drag=T["x2"]); OVER.clear(); OVER.update({"top": 1.} if "top" in q else {}); c = M.colours(M.chain(R, M.N6 + list(OVER), *acc)); OVER.clear()
            out.append(dict(US=E, account=a, book=n, plan=g["yr"], bad=g["dd_bad"], plan_2x=d["yr"], bad_2x=d["dd_bad"], green_day=g["g_day"], green_week=g["g_week"], green_month=g["g_month"], tested_days=c["days"], tested_weeks=c["weeks"], tested_months=c["months"]))
print(pd.DataFrame(out).to_string(index=False))
C = [("night after late selling on 20 foreign index funds and 4 US funds, hourly bars", 24, "10 of 20 markets positive, mix net -0.15"), ("first book in shares, by account size and fee", 12, "QQQ alone 2020-24"), ("smallest order x size x fee, QQQ alone", 60, "theta.csv"), ("night: where to buy and sell, QQQ and SPY", 38, "0.92 to 1.41"),
     ("smallest order x size x fee x half, two funds", 140, "sizes.csv"), ("one fund or two, QQQ or QQQM, x size x smallest order", 252, "small.csv"), ("late orders and double costs", 36, "late.csv"), ("final rule and its neighbours", 57, "claim.txt"), ("signals from Binance's perpetual (with two buggy runs)", 9, "signal_source.txt"),
     ("portfolio: sizes, own money or on top", 60, "port_13500.csv, port_100000.csv"), ("frozen pieces on SMH and GLD", 10, "extra.txt"), ("SMH as a third market", 15, "chips.txt")]
t = pd.DataFrame(C, columns=["family", "versions", "result"]); t.to_csv(L / "trials.csv", index=False); print("trials", t.versions.sum())
