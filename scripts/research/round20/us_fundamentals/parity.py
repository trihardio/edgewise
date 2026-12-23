"""Same filings, same model: the backtest's ensemble score against the live pipeline's (July to September 2026)."""
from lib import *
A, B = np.load(ME / "data/evt2.npz"), np.load(ME / "data_live/evt2.npz"); g0 = np.load(ME / "data/scores.npz")["grand"]; g1 = np.load(ME / "data_live/live_grand.npy")
x = pd.DataFrame(dict(j=A["j"], a=A["a"], g=g0)).merge(pd.DataFrame(dict(j=B["j"], a=B["a"], h=g1)), on=["j", "a"]); x = x[(days[x.a] >= np.datetime64("2026-06-01")) & x.g.notna() & x.h.notna()]; print("filings", len(x), "corr", x.g.corr(x.h).round(4), "of the backtest's > 0.97", int((x.g > .97).sum()), "live also > 0.97:", int(((x.g > .97) & (x.h > .97)).sum()), "> 0.95:", int(((x.g > .97) & (x.h > .95)).sum()))
