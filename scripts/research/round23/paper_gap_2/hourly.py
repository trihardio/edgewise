"""Hour by hour, what each daily coin book made from 22 December on, with the positions it really held; then how much of it moved together."""
import env, json, sys
import numpy as np, pandas as pd
D, OLD = env.HERE / "data", env.HERE.parents[1] / "round22/paper_gap/data"
M = pd.read_parquet(OLD / "minutes.parquet"); print("old minutes", *pd.to_datetime(M.index[[0, -1]], unit="ms"), M.shape)
new = {p.stem: pd.read_parquet(p, columns=["t", "open"]).set_index("t").open for p in (D / "minutes").glob("*.parquet")}
if new: M = pd.concat([M[M.index < min(s.index[0] for s in new.values())], pd.DataFrame(new)]).astype("float64")
M = M.ffill(); print("minutes", *pd.to_datetime(M.index[[0, -1]], unit="ms"), M.shape)
F = pd.read_parquet(D / "funding.parquet" if (D / "funding.parquet").exists() else OLD / "funding.parquet")
H = M[M.index % 3600000 == 0]; R = H.pct_change(fill_method=None)
SNAPS = sys.argv[1:] or ["snap_0723"]
led = [json.load(open(D / s / f"forward-bot/{{}}.json".format(n))) if False else None for s in SNAPS for n in []]
def weights(name):
    """{moment: weights held from then on}: round 22's rebuilt targets for 22 and 23 December, the ledgers' own positions after that."""
    out = {}
    f = OLD / f"w_{name}.parquet"; L = json.load(open(D / SNAPS[0] / f"forward-bot/{name}.json")); days = {pd.Timestamp(d["t"], unit="s").day: d["t"] for d in L["days"] if isinstance(d, dict) and "t" in d}
    if f.exists():
        W = pd.read_parquet(f); W.columns = [int(c) for c in W.columns]
        for d in W:
            if d in days and d < 24: out[days[d]] = W[d]
    for s in SNAPS:
        L = json.load(open(D / s / f"forward-bot/{name}.json")); w = pd.Series({k.replace("BINANCE:", "").removesuffix(".P"): p["qty"] * p["price"] / L["equity"] for k, p in L["positions"].items()}, dtype=float).groupby(level=0).sum()
        for x in L.get("shorts") or []:
            if isinstance(x, dict) and x.get("sym") and x.get("size"): w[x["sym"]] = w.get(x["sym"], 0) - x["size"] * x.get("left", 1) / L["equity"]
        out[(L["last"] or 0) if name not in ("venue_fade",) else L["shorts"][0]["opened"]] = w
    return out
BOOKS = ["flow_book", "flow_v2", "flow_v2_ban", "flow_machine", "ml_book", "ml_picker", "ml_picker_ban", "miner_all", "big_money_lean", "big_money_lean_ban", "lean_okx", "lean_all", "gate_crowd", "unlock_short", "venue_fade", "trend_book"]
P = {}
for n in BOOKS:
    w = weights(n); t = sorted(w); pnl = pd.Series(0.0, R.index)
    for a, b in zip(t, t[1:] + [1e12]):
        on = (R.index / 1000 - 3600 >= a - 1800) & (R.index / 1000 - 3600 < b - 1800)          # a trade in the first half hour counts from the hour
        x = w[a].reindex(R.columns).fillna(0); pnl[on] = (R[on].fillna(0) * x).sum(axis=1)
    P[n] = pnl.where(R.index / 1000 > t[0])
P = pd.DataFrame(P) * 100; P.index = pd.to_datetime(P.index, unit="ms"); P.to_parquet(D / "hourly.parquet")
print("price result by day, %"); print(P.groupby(P.index.floor("D") ).sum(min_count=1).T.round(2).to_csv(sep=" "))
btc, alts = R["BTCUSDT"] * 100, R.drop(columns=["BTCUSDT"]).clip(-.2, .2).mean(axis=1) * 100
btc.index = alts.index = P.index
Q = P[["flow_book", "flow_v2", "flow_machine", "ml_book", "ml_picker", "miner_all", "big_money_lean", "unlock_short"]].dropna()
C = Q.corr(); ev = np.linalg.eigvalsh(C)[::-1]; u = C.to_numpy()[np.triu_indices(len(C), 1)]
print(len(Q), "hours; mean correlation of 8 older books", round(u.mean(), 2), "first factor", round(100 * ev[0] / len(C)), "% of the swings; independent bets", round(len(C) ** 2 / (ev ** 2).sum(), 1))
pc = Q @ np.linalg.eigh(C)[1][:, -1] / Q.std().mean(); print("first factor against bitcoin", round(pc.corr(btc), 2), "against the average coin", round(pc.corr(alts), 2))
for n in Q:
    X = np.column_stack([np.ones(len(Q)), btc[Q.index], alts[Q.index]]); b, *_ = np.linalg.lstsq(X, Q[n], rcond=None); r2 = 1 - (Q[n] - X @ b).var() / Q[n].var()
    others = Q.drop(columns=n).mean(axis=1); print(f"{n:16s} price {Q[n].sum():6.2f}%  beta bitcoin {b[1]:5.2f} average coin {b[2]:5.2f} explain {100*r2:3.0f}%; the market made {float((X[:,1:]@b[1:]).sum()):5.2f}%; likeness to the other seven {Q[n].corr(others):.2f}")
print("bitcoin", round(btc[Q.index].sum(), 2), "average coin", round(alts[Q.index].sum(), 2))
