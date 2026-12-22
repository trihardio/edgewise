"""Extremes of the virtual stop-out scoreboard as a market signal: next days of the alt index by quintile of the share of longs / shorts that were stopped."""
from dipbook import *
from plans import load as lp
import warnings; warnings.filterwarnings("ignore")
ix = idx.fillna(0); L = np.log1p(ix).cumsum()
F = {h: (L.shift(-(h - 1)) - L.shift(1)) for h in (1, 3, 7)}     # day d .. d+h-1; signal known at d 00:00
yrs = pd.Series(pd.to_datetime(px.index * 86400, unit="s").year, px.index)
feats = {}
for kind in ("intraday_k24", "swing_k1"):
    p = lp(kind); p = p[p.M_hold_r.notna()]; g = p.groupby([np.floor(p.M_hold_exit_ts / 86400).astype(int), "side"]).M_hold_r.agg(w=lambda v: (v > 0).sum(), n="size").unstack().reindex(px.index).fillna(0)
    for k in (1, 3, 7):
        r = g.rolling(k).sum().shift(1); wl, ws = r["w"]["long"] / r["n"]["long"], r["w"]["short"] / r["n"]["short"]
        feats[f"{kind[:5]} LONGwin k{k}"] = wl; feats[f"{kind[:5]} SHORTwin k{k}"] = ws; feats[f"{kind[:5]} diff k{k}"] = wl - ws
    made = p.groupby([(p.t_dec // 86400).astype(int), "side"]).size().unstack().reindex(px.index); feats[f"{kind[:5]} longshare made"] = (made["long"] / made.sum(axis=1)).shift(1)
for k in (1, 3, 7): feats[f"index ret k{k}"] = (L - L.shift(k)).shift(1)
for n, f in feats.items():
    pr = f.rolling(365, min_periods=120).rank(pct=True); q = np.ceil(pr * 5).clip(1, 5)
    a = " ".join(f"{(F[3][q == i].mean() * 100):+.2f}" for i in range(1, 6)); s = np.where(q == 5, 1, np.where(q == 1, -1, 0)); 
    pos = pd.Series(s, px.index).rolling(3, min_periods=1).mean(); pn = pos * ix - pos.diff().abs().fillna(0) * .0015
    print(f"{n:24s} 3d fwd by quintile {a} | follow-extremes Sharpe {pn.mean() / pn.std() * 365 ** .5:+.2f}", (pn.groupby(yrs).sum() * 100).round().astype(int).tolist())
