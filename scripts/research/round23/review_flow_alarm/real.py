"""Real days, January 2022 to November 2026: the six-book account with and without the alarm."""
from rule import *
R = {1: pd.read_parquet(O / "b1.parquet"), 2: pd.read_parquet(O / "b2.parquet")}; W = json.load(open(O / "weights.json")); END = "2026-11-30"
PLAN = dict(flowc=.145, lean_two=.181, vote_new1=.132, three_new=.343, engineA=.281, fresh_d=.101)      # pass_drop.csv, frozen today (looks ahead)
COST = dict(flowc=.0015 * 1.5, lean_two=.0010, vote_new1=.004, three_new=.004, engineA=.001, fresh_d=.002)       # one way, share of the book, when its money leaves or comes back


def states(cost, line, start=None, lag=1, back=.5, frozen=False, **k):
    X = R[cost]; out = {}
    for b in B:
        r = X[b].loc[start:END].dropna() if start else X[b].loc[:END].dropna(); on = pd.Series(1., r.index)
        if line:
            if frozen: on[:] = state(r.to_numpy(), line * PLAN[b], back, lag, **k).astype(float)
            else:                                                   # swing from days before each January, the running sum goes on
                s = np.cumsum(r.to_numpy()); top = np.maximum(np.maximum.accumulate(s), 0); f = top - s; h = True; st = np.ones(len(r)); sw = {}
                for i, d in enumerate(r.index):
                    if d.year not in sw: p = R[cost][b].loc[:f"{d.year-1}-12-31"].dropna(); sw[d.year] = p.rolling(5).sum().std() * 73 ** .5 if len(p) > 200 else PLAN[b]
                    L = line * sw[d.year]
                    if h and f[i] > L: h = False
                    elif not h and f[i] < back * L: h = True
                    st[i] = h
                on[:] = np.r_[np.ones(lag), st[:-lag]]
        out[b] = on
    return pd.DataFrame(out).reindex(X.loc["2022":END].index).ffill().fillna(1.)


def chain(cost, on, fc, switch=False):
    X = R[cost].loc["2022":END, B].fillna(0); tot, out, pm = 1., [], None
    for y in range(2022, 2027):
        q = W[f"{fc}_{y}"]; w = pd.Series(q["w"]); m = pd.Series(q["m"]); x = X.loc[str(y), w.index]; s = on.loc[str(y), w.index]; Z = np.zeros((len(x), 3))
        for j, p in enumerate(("cr", "id", "us")):
            k = [b for b in w.index if PLACE[b] == p]
            if not k or m[p] <= 0: continue
            money = w[k] / (fc if p == "cr" else 1); Z[:, j] = ((x[k] * s[k]) @ w[k] + (1 - s[k]) @ money * BILL) / m[p]
            if switch: Z[:, j] -= (on[k].diff().abs().fillna(0).loc[str(y)] @ (w[k] * pd.Series(COST)[k])) / m[p]
        mm = m.reindex(["cr", "id", "us"]).fillna(0).to_numpy(); E = np.cumprod(1 + Z, 0) * mm; t = E.sum(1) + 1 - mm.sum()
        if pm is not None: t = t * (1 - np.abs(mm - pm) @ [.001, .005, .001])
        out.append(pd.Series(tot * t, x.index)); tot = out[-1].iloc[-1]; pm = E[-1] / t[-1]
    v = pd.concat(out); r = v.pct_change(); r.iloc[0] = v.iloc[0] - 1; return r


if __name__ == "__main__":
    for fc in (1, 2):
        base = chain(1, states(1, None), fc); b2 = chain(2, states(2, None), fc); print(f"coins {fc}x  none", stats(base), "| 2x costs", stats(b2)["yr"], stats(b2)["sh"])
        for name, k in (("1.25 swings to date, all history", {}), ("same, from 2022", dict(start="2022")), ("same, two days later, cost of moving", dict(lag=2)), ("1.25 frozen pass_drop", dict(frozen=True)), ("frozen, from 2022", dict(frozen=True, start="2022"))):
            on = states(1, 1.25, **k); x = chain(1, on, fc, "cost" in name); x2 = chain(2, states(2, 1.25, **k), fc, "cost" in name)
            print(f"  {name:38s}", stats(x), "| 2x", stats(x2)["yr"], stats(x2)["sh"], "| equal swings", equal(x, base), "| 2x", equal(x2, b2), "| out %", (100 * (1 - on.mean())).round().astype(int).tolist(), "stops", (on.diff() < 0).sum().tolist())
