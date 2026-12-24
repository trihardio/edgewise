"""Stock sleeves built from 49 US industries (French, daily, gross of fund fees) and the same rules on real sector ETFs."""
import numpy as np
import pandas as pd
from eng import ME, month_ends, stats

RS = ME.parents[1]


def french49():
    raw = (RS / "round19/us_leverage/data/49_Industry_Portfolios_daily.csv").read_text(errors="replace").splitlines()
    h = next(i for i, l in enumerate(raw) if l.startswith(","))
    cols, rows = [c.strip() for c in raw[h].split(",")[1:]], []
    for l in raw[h + 1:]:
        p = l.split(",")
        if not p[0].strip().isdigit():
            break
        rows.append([p[0]] + [float(v) for v in p[1:]])
    t = pd.DataFrame(rows).set_index(0)
    t.index, t.columns = pd.to_datetime(t.index), cols
    return (t.where(t > -99) / 100).astype("float32")


def book(R, cash, rule, n, dec, side=.001, fee=.003):
    """Monthly weights inside the sleeve; money a rule leaves idle earns bills. Traded one day after the decision."""
    r = R.fillna(0)
    lp = np.log1p(r).cumsum()
    lc = np.log1p(cash).cumsum()
    ex = lp.sub(lc, axis=0)
    have = R.notna().rolling(252).mean() > .95
    t = sum((ex - ex.shift(21 * m) > 0).astype(float) for m in (3, 6, 9, 12)) / 4
    vol = r.ewm(halflife=63).std()
    mom = ex.shift(21) - ex.shift(252)
    calm = r.rolling(756, min_periods=500).std()
    cz, rn = cash.to_numpy(), r.to_numpy()
    out, held = np.zeros(len(R)), np.zeros(R.shape[1])
    turn = 0
    for k, i in enumerate(dec):
        if i + 1 >= len(R):
            break
        ok = have.iloc[i]
        if rule == "mom":
            s = mom.iloc[i].where(ok).nlargest(n).index
            w = pd.Series(1 / n, s)
        elif rule == "calm":
            w = pd.Series(1 / n, calm.iloc[i].where(ok).nsmallest(n).index)
        elif rule == "calm+mom":
            s = (calm.iloc[i].where(ok).rank(ascending=False, pct=True) + mom.iloc[i].where(ok).rank(pct=True)).nlargest(n).index
            w = pd.Series(1 / n, s)
        elif rule == "trend":
            q = ok[ok].index
            iv = 1 / vol.iloc[i][q]
            w = iv / iv.sum() * t.iloc[i][q]
        else:
            q = ok[ok].index
            w = pd.Series(1 / len(q), q)
        w = w.reindex(R.columns).fillna(0).to_numpy()
        b = min(dec[k + 1] + 1 if k + 1 < len(dec) else len(R) - 1, len(R) - 1)
        ch = np.abs(w - held).sum()
        turn += ch
        out[i + 1] -= ch * side
        g = np.cumprod(1 + rn[i + 2:b + 1], 0)
        if not len(g):
            held = w
            continue
        v = g @ w + (1 - w.sum()) * np.cumprod(1 + cz[i + 2:b + 1])
        out[i + 2:b + 1] += v / np.r_[1, v[:-1]] - 1 - fee / 252
        held = w * g[-1] / v[-1]
    return pd.Series(out, R.index), turn / (len(R) / 252)


if __name__ == "__main__":
    X = pd.read_parquet(ME / "data/rets.parquet", columns=["SPX", "NDX", "cash"])
    P = pd.read_parquet(RS / "round19/us_leverage/data/panel.parquet", columns=["cash", "SPX"]).loc["1964-06-01":]
    R = french49().loc["1964-06-01":].reindex(P.index[P.index <= "2026-10-30"])
    dec = month_ends(R.index, "1967-12-01")
    keep = {}
    f = lambda s, c: "{cagr:6.1f} {vol:5.1f} {sharpe:5.2f} {dd:5.1f}".format(**stats(s, c))
    spans = (("1968", "1979"), ("1980", "2003"), ("2004", "2014"), ("2015", "2026"))
    c = P.cash.reindex(R.index)
    print("49 industries".ljust(16), *(f"{a}-{b}".ljust(24) for a, b in spans), "turn")
    print("SPX".ljust(16), *(f(P.SPX.reindex(R.index).loc[a:b], c.loc[a:b]) for a, b in spans), sep=" | ")
    for rule, n in (("equal", 0), ("trend", 0), ("mom", 5), ("mom", 10), ("mom", 15), ("calm", 10), ("calm", 15), ("calm+mom", 10)):
        s, t = book(R, c, rule, n, dec)
        keep[f"{rule}{n}"] = s
        print(f"{rule} {n}".ljust(16), *(f(s.loc[a:b], c.loc[a:b]) for a, b in spans), round(t, 1), sep=" | ")
    pd.DataFrame(keep).to_parquet(ME / "data/ind.parquet")
    E = pd.read_parquet(RS / "round20/attention/data/etf_c.parquet")
    print("ETF file", E.shape, E.index[0], E.index[-1], list(E.columns)[:60])
