"""Open-to-close bets across funds on daily bars (round 20's Yahoo files): gap fade, day habit, yesterday's day, night habit; long the best fifth, short the worst fifth, out at the close. Gross bp a day on $1 long + $1 short, against 4 crossings."""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; L = pd.concat([pd.read_csv(H.parents[1] / f"round22/ndx_stocks_in_play/data/{n}", sep="|").iloc[:, [0, k]].set_axis(["s", "etf"], axis=1) for n, k in (("otherlisted.txt", 4), ("nasdaqlisted.txt", 6))]); ETF = set(L[L.etf == "Y"].s); F = [f for f in sorted((H.parents[1] / "round20/us_arb/data/yh").glob("*.parquet")) if f.stem in ETF]; O, C, V = {}, {}, {}
for f in F:
    d = pd.read_parquet(f); d.columns = [str(c).lower() for c in d.columns]
    if not {"open", "close", "volume"} <= set(d.columns): continue
    if not isinstance(d.index, pd.DatetimeIndex): k = next((c for c in d if c in ("date", "d", "time")), None); d = d.set_index(pd.DatetimeIndex(d[k])) if k else d
    if not isinstance(d.index, pd.DatetimeIndex): continue
    d.index = d.index.tz_localize(None).normalize(); d = d[~d.index.duplicated()]; O[f.stem], C[f.stem], V[f.stem] = d.open, d.close, d.volume
cal = O["SPY"].dropna().index if "SPY" in O else pd.DataFrame(O).dropna(thresh=20).index; O, C, V = (pd.DataFrame(z).reindex(cal)["2005":] for z in (O, C, V)); print("funds", O.shape[1], O.index[0].date(), O.index[-1].date()); adv = (C * V).rolling(60).median().shift(1); day = C / O - 1; gap = O / C.shift(1) - 1; gap = gap.where(gap.abs() < .2); day = day.where(day.abs() < .2); vol = day.rolling(60).std().shift(1)
for lim in (5e7, 3e8):
    ok = (adv >= lim) & vol.notna() & day.notna(); print(f"${lim / 1e6:.0f}m+ a day: funds a day", round(ok.sum(axis=1)["2010":].mean(), 1), "in 2022-26", round(ok.sum(axis=1)["2022":].mean(), 1))
    for n, s in {"gap fade": -gap / vol, "day habit 20": day.rolling(20).mean().shift(1) / vol, "day habit 250": day.rolling(250).mean().shift(1) / vol, "yesterday's day, against": -day.shift(1) / vol, "night habit 60, against": -gap.rolling(60).mean().shift(1) / vol}.items():
        k = s.where(ok).rank(axis=1, pct=True); w = (k > .8) * 1. - (k <= .2) * 1.; w = w.div((w > 0).sum(axis=1).clip(lower=1), axis=0); r = (w * day).sum(axis=1)["2006":] * 1e4; t = lambda q: f"{q.mean():5.1f} bp (t {q.mean() / q.std() * len(q) ** .5:4.1f})"; print(f"   {n:26s} 2006-14 {t(r[:'2014'])}  2015-21 {t(r['2015':'2021'])}  2022-26 {t(r['2022':])}")
