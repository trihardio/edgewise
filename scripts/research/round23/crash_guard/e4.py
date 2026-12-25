"""Stops and lost shorts inside a cascade, minute by minute, netted book at 1x. All numbers are the end of the day (and the worst minute), in % of the crypto money; positive = loss.
Lost shorts: the exchange takes every short away at minute m (its close). What to do with the longs: keep them, or sell them all `lag` minutes later at that minute's LOW. m runs over every minute from 30 before to 60 after the market's worst quarter-hour in which shorts are in profit; mean and worst over m.
Stops: a long (or either leg) is closed when it is x% against its price at the start of the day, filled at the low (high) of the next minute."""
from rules import *
n = AF * Wf0 + AL * Wl0; cs = pd.read_csv(H / "cascades.csv", parse_dates=["bar"]); A, S = [], []
for f in sorted((D / "m1").glob("*_klines.npz")):
    d = f.name[:10]; j, lo, hi, c = day(d); w = n[DAYS.get_loc(pd.Timestamp(d))][j]; p, s = np.maximum(w, 0), np.minimum(w, 0); Lc, Ll, Sc = c @ p, lo @ p, c @ s; b = cs[cs.utc_day == d].bar; k = b.iloc[0].hour * 60 + b.iloc[0].minute if len(b) else 650; ms = [m for m in range(max(k - 30, 0), min(k + 60, 1300)) if Sc[m] > 0]; r = dict(d=d, base_end=-(Lc + Sc)[-1], base_worst=-(Lc + Sc).min())
    if ms: v = np.array([-(Sc[m] + Lc[-1]) for m in ms]); u = np.array([-(Sc[m] + Ll[m:].min()) for m in ms]); r |= dict(keep_end=v.mean(), keep_end_bad=v.max(), keep_worst=u.max())
    for lag in (1, 5, 15, 60):
        if ms: v = np.array([-(Sc[m] + Ll[min(m + lag, 1439)]) for m in ms]); r |= {f"cut{lag}_end": v.mean(), f"cut{lag}_bad": v.max()}
    A.append(r); q = dict(d=d, none=-(Lc + Sc)[-1])
    for x in (.1, .2, .3, .5):
        for side in ("longs", "both"):
            tot = 0.
            for z, W, T, F in (((lo <= -x), p, lo, 1), ((hi >= x), s, hi, 1)):
                hit = z.any(0); i = np.minimum(z.argmax(0) + 1, 1439); fill = T[i, np.arange(len(j))]; end = c[-1]; tot += (W * np.where(hit & ((side == "both") | (W is p)), fill, end)).sum()
            q[f"{side} {int(100*x)}%"] = -tot
    S.append(q)
a, s = (pd.DataFrame(v).set_index("d") * 100 for v in (A, S)); a.round(2).to_csv(H / "e4_lost_shorts.csv"); s.round(2).to_csv(H / "e4_stops.csv"); e = a.index < EARLY
print(len(a), "cascades"); print("lost shorts: mean early, mean late, 10 Oct"); print(pd.DataFrame(dict(early=a[e].mean(), late=a[~e].mean(), oct10=a.loc["2025-10-10"], worst=a.max())).round(1).to_string()); print("stops, end of day"); print(pd.DataFrame(dict(early=s[e].mean(), late=s[~e].mean(), oct10=s.loc["2025-10-10"], worst=s.max(), better=(s.lt(s.none, axis=0)).mean())).round(2).to_string())
