"""Rolling choice over every losing rule, its mirror, and hedged or not: each January pick from past years only, trade the next."""
from common import *
A = np.load(DATA / "sleeves.npy"); names = pd.read_csv(DATA / "sleeves.csv").iloc[:, 0].tolist()
days = pd.date_range("2020-01-01", "2026-11-30", freq="D", tz="UTC")
A = A[:, :, :len(days)]
G, F, BH, C, ACT = (A[:, i] for i in range(5))
yr = days.year.to_numpy()


def build(cost=1.0):
    """four versions of each sleeve: long, short, long against BTC, short against BTC"""
    hc = ACT * 1.4e-3
    out = [G - F - cost * C, -G + F - cost * C, G - F - BH - cost * (C + hc), -G + F + BH - cost * (C + hc)]
    return np.stack(out, 1).reshape(-1, G.shape[1]), [f"{n}|{v}" for n in names for v in ("L", "S", "LH", "SH")]


def sr(x, ax=-1):
    return x.mean(ax) / (x.std(ax) + 1e-9) * np.sqrt(365)


def stats(x, d=days):
    s = pd.Series(x, d); s = s[s.ne(0).cummax()]
    eq = (1 + s).cumprod(); n = len(s) / 365
    return dict(cagr=(eq.iloc[-1] ** (1 / n) - 1) * 100, sr=sr(s.to_numpy()), dd=-(eq / eq.cummax() - 1).min() * 100,
                yrs=" ".join(f"{((1 + g).prod() - 1) * 100:+.0f}" for _, g in s.groupby(s.index.year)))


if __name__ == "__main__":
    pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 60)
    X, nm = build(); X2, _ = build(2.0)
    print(X.shape)
    full = sr(X[:, days >= "2020-07-01"])
    ysr = np.stack([X[:, yr == y].sum(1) for y in range(2020, 2027)], 1)
    o = np.argsort(-full)[:25]
    for i in o[:14]:
        print(f"{nm[i]:40s} SR {full[i]:.2f}", np.round(ysr[i] * 100).astype(int))
    rng = np.random.default_rng(0)
    rows = []
    for k in (5, 10, 20, 50, 100):
        for crit in ("sr", "t_minyear"):
            r, r2 = np.zeros(len(days)), np.zeros(len(days))
            for y in range(2022, 2027):
                tr, te = yr < y, yr == y
                s = sr(X[:, tr])
                if crit == "t_minyear":
                    s = np.stack([sr(X[:, yr == z]) for z in range(2021, y)], 1).min(1)
                active = (np.abs(X[:, tr]) > 0).mean(1) > .1
                s = np.where(active, s, -9)
                pick = np.argsort(-s)[:k]
                v = X[pick][:, tr].std(1) + 1e-9
                w = (1 / v) / (1 / v).sum()
                r[te], r2[te] = w @ X[pick][:, te], w @ X2[pick][:, te]
            m = yr >= 2022
            rows.append(dict(k=k, crit=crit, **stats(r[m], days[m]), sr2x=sr(r2[m])))
    print(pd.DataFrame(rows).round(2).to_string(index=False))
    # persistence: does past Sharpe rank next-year Sharpe at all?
    for y in range(2022, 2027):
        a, b = sr(X[:, yr < y]), sr(X[:, yr == y]); ok = (np.abs(X[:, yr < y]) > 0).mean(1) > .1
        print(y, "rank corr past vs next Sharpe", round(pd.Series(a[ok]).corr(pd.Series(b[ok]), method="spearman"), 3), "| top 5% next-year median SR", round(np.median(b[ok][a[ok] > np.quantile(a[ok], .95)]), 2), "all", round(np.median(b[ok]), 2))
