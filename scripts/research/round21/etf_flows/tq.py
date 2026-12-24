"""TQQQ and SQQQ money alone as a clock for QQQ; four corners: price up or down while the crowd adds or leaves."""
from roll import *
n_, a_ = wide(); r_ = n_.pct_change(fill_method=None); fl = (a_ - a_.shift(1) * (1 + r_)).reindex(IX); A = a_.reindex(IX); Q = "NDX"; q = oo[Q]
S = {"TQQQ": fl.TQQQ / A.TQQQ, "SQQQ": -fl.SQQQ / A.SQQQ, "QLD": fl.QLD / A.QLD, "QID": -fl.QID / A.QID, "TQQQ+SQQQ$": (3 * fl.TQQQ - 3 * fl.SQQQ) / (3 * A.TQQQ + 3 * A.SQQQ), "UPRO+SSO$": (3 * fl.UPRO + 2 * fl.SSO) / (3 * A.UPRO + 2 * A.SSO), "SPXU+SDS$": -(3 * fl.SPXU + 2 * fl.SDS) / (3 * A.SPXU + 2 * A.SDS), "SH+PSQ": -(fl.SH + fl.PSQ) / (A.SH + A.PSQ), "all$": P["flow"][IDX].sum(axis=1) / G[IDX].sum(axis=1)}
rows = []
for k, s in S.items():
    for n in (5, 10, 20, 40):
        z = zz(s.rolling(n).sum()); w = pd.DataFrame({Q: (-z).clip(-1, 1).rolling(5, min_periods=1).mean()}).fillna(0); x = pnl(w)[0]["2011":"2026-08"]; rows.append((k, n, st(x[:"2018"])["sharpe"], st(x["2019":])["sharpe"], *nw(x, q.reindex(x.index))))
print(pd.DataFrame(rows, columns="fund n sh11_18 sh19_26 alpha t beta".split()).to_string(index=False))
f = S["all$"]
for n in (5, 20):
    z = f.rolling(n).sum(); z = (z - z.rolling(500, min_periods=120).mean()) / z.rolling(500, min_periods=120).std(); up = O[Q].pct_change(n) > 0
    for h in (5, 20):
        fw = (O[Q].shift(-1 - h) / O[Q].shift(-1) - 1) * 100
        for a, b in (("2008", "2016"), ("2017", "2026")): print(n, h, a, {f"{'up' if i else 'down'}/{j}": (round(float(fw[a:b][(up == i) & g][:].mean()), 2), int(((up == i) & g)[a:b].sum())) for i in (True, False) for j, g in (("add", z > .5), ("mid", z.abs() <= .5), ("leave", z < -.5))})
