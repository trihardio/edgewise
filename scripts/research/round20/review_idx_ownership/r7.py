from core import *
from r5 import B, chain, f
sel = lambda t: B[[k for k in B if t(*k.split("|"))]]
print("=====")
for nm, t in {"lab's 24: 4 parts, hold 15": lambda r, o, h, n: o in ("0", "15", "30", "45") and h == "15", "96: 4 parts x 4 lengths": lambda r, o, h, n: o in ("0", "15", "30", "45"), "72: 12 starts, hold 15": lambda r, o, h, n: h == "15",
              "24: start of quarter only, 4 lengths": lambda r, o, h, n: o == "0", "96 without hold 5": lambda r, o, h, n: o in ("0", "15", "30", "45") and h != "5"}.items():
    s = sel(t); c, pk = chain(s); a, b = f(c, "2021-01-01"), f(c, "2014-01-01", "2020-12-31"); print(nm, s.shape[1], "| 21-26", a["cagr"], a["sh"], a["dd"], [round(x) for x in a["yrs"]], "| 14-20", b["cagr"], b["sh"], "|", [pk[y] for y in range(2021, 2027)])
    if nm.startswith("96: "): c.rename("ret").rename_axis("date").to_csv(D.parent / "corrected_quarter_opener.csv")
e = sel(lambda r, o, h, n: o == "0" and h != "5").mean(axis=1); print("average of the 18 start-of-quarter books, hold 10 to 20", f(e, "2021-01-01"), f(e, "2011-01-01", "2020-12-31"))
g = B["2021":]; z = pd.Series({k: f(g[k], "2021-01-01")["cagr"] for k in B if k.split("|")[1] == "0"}); print("start of quarter books 2021-26, CAGR by length", {h: [round(z[k]) for k in z.index if k.split("|")[2] == h] for h in ("5", "10", "15", "20")})
# day by day: average excess of the fixed rule's names, sessions 1 to 30 after the quarter turns
I = [q - 1 for q in QS if DAYS[q] >= pd.Timestamp("2021-01-01")]; p = []
for i in I:
    c = list(score(i).index[:10]); p.append([RN[c].iloc[i + 1 + d].mean() * 100 for d in range(30)])
p = np.array(p); print("mean day return by session, sums of 5", (p.mean(0).reshape(6, 5).sum(1)).round(2))
# which names of mine did the lab treat as locked on the buy day
t = pd.read_csv(D / "trades.csv", parse_dates=["buy"]); lu = pd.read_parquet(D.parents[1] / "idx_ownership/data/p_lock_up.parquet"); lu.columns = [x.replace("IDX:", "") for x in lu.columns]
t["lab_locked"] = [bool(lu.at[b, c] > .5) if c in lu.columns and b in lu.index else None for b, c in zip(t.buy, t.code)]; k = t[t.lab_locked == True]; print("lab skipped as locked", len(k), [(c, str(b.date()), round(r, 2)) for c, b, r in zip(k.code, k.buy, k.ret)], "their pnl %", round(k.pnl.sum() * 100, 1))
