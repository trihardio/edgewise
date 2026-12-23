"""Attacks on the tested history: costs, drift, one year, one book, tails."""
from base import *
R = panel(); X2 = dict(flow2=27.9, flow1=None, lean=34.0, vote=28.4, nthree=30.0, engineA=20.6, filing=13.6)      # a year at 2x cost, from the reviews
C2 = R.copy()
for b, k in X2.items():
    g = np.log1p(R[b].dropna()).mean() * 365; C2[b] = R[b] - max(0, g - (np.log1p(k / 100) if k else g * .7)) / 365
br = lambda s: f"{s['yr']:.1f}/{s['sharpe']:.2f}/{s['fall']:.1f}"


def drift(menu, cap, size, fee=.0007):
    """Books drift inside a pot; crypto is reset to its size each month and pays `fee` on what it trades, stocks are reset each January."""
    out, tot = [], 1.
    for y in range(2022, 2027):
        w, m = weights(R, f"{y}-01-01", menu, cap, size); X = R.loc[f"{y}-01-01":min(pd.Timestamp(y, 12, 31), END)].fillna(0); E = 0
        for p in P3:
            bs = [b for b in w.index if PLACE[b] == p]; lev = (w[bs] / m[p]).to_numpy(); v = 1.; path = []
            for _, q in X[bs].groupby(X.index.month if p == "cr" else np.zeros(len(X))):
                g = np.cumprod(1 + q.to_numpy(), 0); e = v * (1 + (g - 1) @ lev); path.append(e)
                if p == "cr": e[-1] -= v * fee * np.abs(lev * g[-1] - lev * e[-1] / v).sum()
                v = e[-1]
            E = E + m[p] * np.concatenate(path)
        out.append(pd.Series(tot * (E + 1 - m.sum()), X.index)); tot = out[-1].iloc[-1]
    x = pd.concat(out); return x.pct_change().fillna(x.iloc[0] - 1)


for a, (menu, cap, size) in ACC.items():
    x = chain(R, menu, cap, size); y25 = x[x.index.year != 2025]; print(f"\n{a} base {br(stats(x))} | 2x costs {br(stats(chain(C2, menu, cap, size)))} | crypto 1x {br(stats(chain(R, menu, cap, 1.)))} | books drift {br(stats(drift(menu, cap, size)))} | without 2025 {100 * ((1 + y25).prod() ** (365 / len(y25)) - 1):.1f}")
    big = x.sort_values(ascending=False); z = x.copy(); z[big.index[:10]] = 0; print("  without best 10 days", br(stats(z)), "| 2x costs and without 2025", round(100 * ((1 + chain(C2, menu, cap, size)).loc[lambda s: s.index.year != 2025].prod() ** (365 / len(y25)) - 1), 1))
    print("  without one book:", {b: br(stats(chain(R, [q for q in menu if q != b], cap, size))) for b in menu})
    d = R.loc["2026-12-01":"2026-12-21"]; w, m = weights(R, "2026-01-01", menu, cap, size); k = (1 + d.fillna(0)).prod() - 1; k["flow2"] = -.0184; print("  December 1-21:", round(100 * float((w * k[w.index]).sum()), 1), (100 * k[list(w.index)]).round(1).to_dict())
W5 = R.rolling(7).sum().iloc[::7]; print("\nmean of the other books, % a week, in the worst tenth of weeks for ...")
for b in SIX: s = W5[b].dropna(); q = W5.loc[s[s <= s.quantile(.1)].index]; print(f"  {b}: n {len(q)}", (100 * q[SIX].mean()).round(1).to_dict())
Q = lambda a, b: (100 * ((1 + R.loc[a:b, SIX].dropna(axis=1, how='all').fillna(0)).prod() - 1)).round(1).to_dict()
print("2020-02-20 to 03-31", Q("2020-02-20", "2020-03-31"), "\n2025-10-10 to 13", Q("2025-10-10", "2025-10-13"), "\n2022-05-05 to 06-20", Q("2022-05-05", "2022-06-20"), "\n2018-10-01 to 12-24", Q("2018-10-01", "2018-12-24"), "\n2026-01-20 to 02-05", Q("2026-01-20", "2026-02-05"), "\n2024-08-01 to 08", Q("2024-08-01", "2024-08-08"))
