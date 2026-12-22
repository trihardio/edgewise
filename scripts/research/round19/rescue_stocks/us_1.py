"""Gap Drift and Oversold on the point-in-time S&P 1500 + Nasdaq-100: abnormal return (stock minus equal-weight universe) after the signal, by era."""
from us_lib import *
Z = load(); day = pd.DatetimeIndex(Z["day"]); O, H, L, C, raw, DV = (Z[k] for k in ("O", "H", "L", "C", "raw", "DV")); U = Z["sp500"] | Z["sp400"] | Z["sp600"] | Z["ndx"]; U &= raw > 5
r = C / lag(C) - 1; gap = O / lag(C) - 1; dv20 = lag(roll(DV, 20, "mean")); rv = DV / dv20; tr = np.fmax(H - L, np.fmax(abs(H - lag(C)), abs(L - lag(C)))); atr = roll(tr, 14, "mean"); m20, m200 = roll(C, 20, "mean"), roll(C, 200, "mean"); sd = roll(C, 20, "std")
z = (C - m20) / sd; pos = (C - L) / np.where(H > L, H - L, np.nan); up = np.where(r > 0, r, 0); mom = C / lag(C, 252) - 1; Oh = np.where(np.isfinite(O), O, C)
big = Z["sp500"] | Z["ndx"]
sig = {"gap>4 rv>3 c>o": (gap > .04) & (rv > 3) & (C > O), "gap>4 rv>3": (gap > .04) & (rv > 3), "gap>8 rv>3": (gap > .08) & (rv > 3), "ret>8 rv>3": (r > .08) & (rv > 3), "gap<-4 rv>3 c<o": (gap < -.04) & (rv > 3) & (C < O), "ret<-8 rv>3": (r < -.08) & (rv > 3),
       "oversold z<-1.5 pos<.1": (z < -1.5) & (pos < .1), "oversold z<-2.5": z < -2.5, "z<-2 above200": (z < -2) & (C > m200), "z<-2 below200": (z < -2) & (C < m200), "r<-5% rv<1.5": (r < -.05) & (rv < 1.5)}
ab = {}
for h in (1, 5, 20, 60, 120):
    f = np.full_like(C, np.nan); f[:-h - 1 + 1 - 1] = (C[h + 0:][1:] / Oh[1:][: len(C) - h - 1] - 1)[: len(C) - h - 1] if h > 0 else 0
    f = np.where(U, f, np.nan); f = np.clip(f, -1, 3); ab[h] = f - np.nanmean(f, 1, keepdims=True)
y = day.year.to_numpy(); eras = [(2008, 2011), (2012, 2015), (2016, 2019), (2020, 2022), (2023, 2024), (2025, 2026)]
for nm, uu in (("S&P500+NDX", big), ("S&P400+600", U & ~big)):
    print(nm, "  abnormal % by era", eras)
    for s, m in sig.items():
        m = m & uu & U; print(f"{s:24s} n={int(m.sum()):6d} " + " | ".join(f"h{h} " + " ".join(f"{100 * np.nanmean(np.where(m[(y >= a) & (y <= b)], ab[h][(y >= a) & (y <= b)], np.nan)):5.1f}" for a, b in eras) for h in (5, 20, 60)))
