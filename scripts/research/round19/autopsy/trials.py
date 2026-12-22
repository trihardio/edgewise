"""Collect every version tried into trials.csv, and save the best failed book's rolling returns."""
from dipbook import *
rows = []
def add(fam, name, metric, val, note=""): rows.append(dict(family=fam, version=name, metric=metric, value=val, note=note))
v = pd.read_csv(H / "data/variants.csv")
for x in v.itertuples(): add("paper replay (1m bars)", f"{x.v} | {x.g}", "R a plan", x.R, f"n {x.n} t {x.t}")
for x in pd.read_csv(H / "data/dipgrid.csv").itertuples(): add("dip book, side by alt momentum", f"k{x.k} {x.col} slots{x.slots} {x.lv} top{x.top}", "Sharpe", x.sh, f"cagr {x.cagr} dd {x.dd}")
for x in pd.read_csv(H / "data/fcast_trials.csv").itertuples(): add("hourly forecast as a trade", f"{x.side} {x.sig} span{x.span} hi{x.hi} lo{x.lo} {x.mode}", "Sharpe", x.sh, x.y)
for f in ("idx_exec3", "idx_exec4"):
    for x in pd.read_csv(H / f"data/{f}.csv").itertuples(): add("IDX leaders, fill at the close", f"{f} N{x.N} tm{x.tm} kq{x.kq} {x.v}", "CAGR", x.new, f"base {x.base}; {'WRONG: ignores limit locks' if f == 'idx_exec3' else 'limit locks respected'}")
for k in (1, 3, 7, 14, 30, 60):
    for kind in ("intraday", "swing"):
        for m in ("follow", "fade"): add("scoreboard side", f"{kind} k{k} {m}", "see sidevote.py", np.nan)
for k in (1, 3, 7, 14, 30):
    for col in ("limit", "market"):
        for m in ("score", "index", "disagree"): add("scoreboard vs index", f"{col} k{k} {m}", "see sidevote2.py", np.nan)
for k in (1, 3, 7, 14):
    for s_ in ("both", "long", "short"): add("dip book first pass", f"k{k} {s_}", "see dipbook.py", np.nan)
for n in ("prot", "market entry", "all long", "all short"): add("dip book first pass", n, "see dipbook.py", np.nan)
for kind in ("intraday", "swing"):
    for s_ in ("long", "short"):
        for e in ("made", "filled", "stopped", "won", "unfilled"): add("coin after event", f"{kind} {s_} {e}", "see coinevents.py", np.nan)
    for q in (0, .5, .8, .9, .95, .98): add("learner", f"{kind} top {1 - q:.0%}", "see learner.py", np.nan)
for n in range(23): add("scoreboard extremes", f"feature {n}", "see capit.py", np.nan)
for n in range(48 + 12 + 18): add("paper claims on history", f"cell {n} (hour, level, stop width)", "see plans.py", np.nan)
for n in range(6): add("IDX leaders, fill at the close", f"idx_exec2 version {n}", "see idx_exec2.py", np.nan)
t = pd.DataFrame(rows); t.to_csv(H / "trials.csv", index=False); print(len(t)); print(t.groupby("family").size().to_string())
g = pd.read_csv(H / "data/dipgrid.csv"); X = pd.read_parquet(H / "data/dipgrid.parquet"); X.columns = range(X.shape[1]); ch = []
for y in range(2021, 2027):
    tr = X[X.index.year < y]; b = (tr.mean() / tr.std()).nlargest(10).index; ch.append(X.loc[X.index.year == y, b].mean(axis=1))
r = pd.concat(ch); r.rename("ret").rename_axis("date").to_csv(H / "returns_DEAD_dip_book.csv"); print(stats(r), r.index[-1])
c = pd.read_csv(H / "data/trades.csv"); c = c[c.mkt == "crypto"]; c["bot"] = c.botrun.notna(); print(c.groupby("bot").pnl.agg(["size", "sum"]).round())
import json; d0 = json.load(open(H / "data/paper_snapshot.json"))["trades"]; ts = pd.Timestamp("2026-11-30 15:35").timestamp(); q = [x for x in d0 if x["market"] == "crypto" and x["opened"] <= ts < x["closed"]]; print("margin in use", round(sum(x["margin"] or 0 for x in q)), sorted({x["leverage"] for x in q}))
