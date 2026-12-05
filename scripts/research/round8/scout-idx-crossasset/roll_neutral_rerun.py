"""Roll-neutral rerun for the two settlement-only continuous series whose big jumps sit on month starts (CPO=F: 17 of 17, MTF=F: 16 of 43).
Neutral series = cumulative sum of log returns with the returns of the first 2 sessions of each month set to 0 (drops real moves on those days too).
Same signals, same targets, design dates only; only the commodity series differs. Basket events as in commodity_breakout_first.py."""
import numpy as np, pandas as pd, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lead_lag_design import ld, basket, asof_prior, BASK
def neutral(px):
    r = np.log(px).diff().fillna(0); rank = pd.Series(1, index=px.index).groupby(px.index.to_period("M")).cumsum()
    return np.exp(r.where(rank > 2, 0).cumsum())
for b, tk in [("cpo","CPO=F"),("coal","MTF=F")]:
    r, n = basket(BASK[b]); r = r.dropna(); D = r.index; cum = (1 + r).cumprod()
    fwd = pd.Series(cum.shift(-5).values / cum.values - 1, index=D); f20 = pd.Series(cum.shift(-20).values / cum.values - 1, index=D)
    for name, px in (("raw", ld(tk)), ("roll-neutral", neutral(ld(tk)))):
        out = []
        for sn, s in (("r20", np.log(px / px.shift(20))), ("sma200", px / px.rolling(200).mean() - 1)):
            x = asof_prior(s.dropna(), D, 1); df = pd.DataFrame({"x": x, "f": fwd}).dropna()
            cors = [df.iloc[ph::5].x.corr(df.iloc[ph::5].f, method="spearman") for ph in range(5)]; q = df.iloc[0::5]
            out.append(f'{sn} rho[{min(cors):+.2f},{max(cors):+.2f}] up{100*q[q.x>0].f.mean():+.2f}({(q.x>0).sum()}) dn{100*q[q.x<=0].f.mean():+.2f}({(q.x<=0).sum()})')
        newhi = (px >= px.rolling(120).max()).astype(float); nh = asof_prior(newhi, D, 1)
        ev = (nh == 1) & ((cum / cum.rolling(120).max() - 1) < -0.03); last, keep = -99, []
        for i, (d, e) in enumerate(ev.items()):
            if e and i - last >= 20: keep.append(d)
            if e: last = i if i - last >= 20 else last
        k = pd.Index(keep)
        print(f"{b} {tk} {name}: " + " | ".join(out) + f" | breakout-first events={len(k)} next5 {100*fwd.reindex(k).mean():+.2f}% next20 {100*f20.reindex(k).mean():+.2f}%")
