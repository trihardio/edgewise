"""A twelfth of the account is renewed on the 1st of each month: the units held are the mean of the last twelve decisions, each the mean of its recipes. So no start day is chosen."""
import pickle
from e14_month import *


def units(k, pools, hows, back=12, first="2022-01-01", last="2027-01-01", raw=None):
    """{month: units per dollar}. back=12: the mean of the last twelve decisions."""
    raw = raw or pickle.load(open(H / f"data/monthly_{k}.pkl", "rb")); M = pd.DataFrame({d: pd.DataFrame([w for (p, t, h), w in o.items() if p in pools and h in hows and w]).fillna(0).mean() for d, o in raw.items()}).T.fillna(0)
    S = M.rolling(back, min_periods=back).mean() if back > 1 else M; return S.loc[first:last]


def run(R, S, g, t1="2026-12-20", trade=.001, move=(.001, .005, .001), detail=False):
    """Daily returns. Inside a month every place keeps its own books at their units; on the 1st units go back to plan. Costs: 0.1% of every unit traded for the renewal, and the money that moves between places."""
    out, tot, pm, pw = [], 1., None, None; cols = list(S.columns); c = money(cols, g).to_numpy(); pl = PL[cols].to_numpy(); u = g[1] if isinstance(g, tuple) else 1.; lev = np.array([G[n] if PL[n] == "cr" and n not in CARRY else 1. for n in cols])
    for d, w in S.iterrows():
        e = min(d + pd.offsets.MonthEnd(0), pd.Timestamp(t1))
        if d > pd.Timestamp(t1): break
        w = w.to_numpy(); X = np.array(R.loc[d:e, cols].fillna(0)); m = np.array([(c * w)[pl == p].sum() for p in ("cr", "id", "us")]); E = np.zeros((len(X), 3))
        for i, p in enumerate(("cr", "id", "us")):
            if m[i] > 0: r = X[:, pl == p] @ w[pl == p] / m[i] - (.055 / 365 * (u - 1) if p == "us" else 0); E[:, i] = m[i] * np.cumprod(1 + np.maximum(r, -1))
        t = E.sum(1) + 1 - m.sum(); fee = 0. if pw is None else trade * (np.abs(w - pw) * lev).sum() + np.abs(m - pm) @ np.array(move); t = t * (1 - fee); out.append(pd.Series(tot * t, R.loc[d:e].index)); tot = out[-1].iloc[-1]; pm = E[-1] / t[-1]; pw = w
    x = pd.concat(out); return x / x.shift(1).fillna(1.) - 1


if __name__ == "__main__":
    rows, X = {}, {}; A, B_ = ("erc", "minvar", "half", "money"), ("half", "money")
    for k in ("calm", "mid", "rich"):
        g = RULE[k][0]
        for pn, pools in (("hedged", ("hedged",)), ("all", ("all",)), ("all + hedged", ("hedged", "all"))):
            for hn, hows in (("all ways", A), ("calm ways", ("erc", "minvar")), ("dollars", B_)):
                S = units(k, pools, hows); x2, x1 = run(R2, S, g), run(R1, S, g); s, s1 = green(x2, True), green(x1); a = shape(S.iloc[-1][S.iloc[-1] > 0], g); X[f"{k} {pn}, {hn}"] = x2
                rows[f"{k} {pn}, {hn}"] = {c: s[c] for c in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rw", "rm", "years")} | {"yr1": s1["yr"], "d1": s1["day"], "w1": s1["week"], "m1": s1["month"], "books": a["books"], "crash": a["crash"]}
    for back in (1, 3, 6):
        S = units("calm", ("hedged", "all"), A, back); s = green(run(R2, S, RULE["calm"][0]), True); rows[f"calm all + hedged, all ways, last {back} months"] = {c: s[c] for c in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rw", "rm", "years")}
    t = pd.DataFrame(rows).T; t.to_csv(H / "data/stag.csv"); pd.DataFrame(X).to_parquet(H / "data/stag.parquet"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
