"""Views of crisis and market articles as a clock for SPY. In or out by where attention stands against its own recent past; season taken out by last year's value; shifted-signal luck test."""
from lib2 import *
o = pd.read_parquet(ME / "data/etf_o.parquet"); d = o.index[o.index >= "2015-05-04"]; o = o.reindex(d); r = (o.shift(-1) / o - 1).fillna(0); cash = r["BIL"].clip(0, .001)
a = pd.read_parquet(ME / "data/wiki_macro.parquet"); cal = pd.date_range("2015-05-02", d[-1]); V = a.pivot(index="d", columns="id", values="h").reindex(cal).fillna(0).astype(float); pos = np.searchsorted(cal, d)
G = dict(fear="crash crash29 crash87 dotcom bubble econbubble recession depression bear gfc inflation unemp bankrun bankruptcy margin short vix fearindex default".split(), fin="stock stockmkt bond option putopt callopt dividend etf hedge sp500 dow nasdaq nasdaq100 interest fed tbill yieldcurve qe debt daytrade buffett".split(), placebo="wheat corn soy coffee cocoa sugar cotton copper silver platinum palladium natgas ww3 nuclear".split()); G["all"] = G["fear"] + G["fin"]
rng = np.random.default_rng(0)
def sig(g, f, s, seas):
    z = np.log((V[g].rolling(f).mean() + 1) / (V[g].rolling(s).mean() + 1)); z = z - z.shift(364) if seas else z; return pd.Series(z.mean(axis=1).shift(1).to_numpy()[pos], d)
def shift_p(w, x, n=2000):
    """chance that the same in/out pattern, moved in time, did as well"""
    w, x = w.to_numpy(), x.to_numpy(); m = (w * x).sum(); k = rng.integers(60, len(w) - 60, n); return np.mean([(np.roll(w, i) * x).sum() >= m for i in k])
if __name__ == "__main__":
    S0 = "2018-06-01"; x = (r.SPY - cash)
    for g in G:
        for seas in (0, 1):
            for f, s in ((3, 28), (7, 56), (14, 90), (28, 182)):
                y = sig(G[g], f, s, seas); q = y.rolling(504, min_periods=252).rank(pct=True); row = []
                for lo, hi in ((0, .2), (.2, .5), (.5, .8), (.8, 1.01)): w = ((q >= lo) & (q < hi)).astype(float)[S0:]; row.append(f"{252e2 * x[S0:][w > 0].mean():+5.0f}")
                w = (q < .5).astype(float)[S0:]; b = w * x[S0:] - 2e-4 * w.diff().abs().fillna(0); w2 = (q < .2).astype(float)[S0:]; print(f"{g:7} seas{seas} {f}/{s:3} SPY excess %/yr by attention bucket low..high {' '.join(row)} | below median: sr{st(b, 252)['sr']:5.2f} p{shift_p(w, x[S0:]):5.2f} | lowest fifth p{shift_p(w2, x[S0:]):5.2f} months " + "".join(f"{v:3.0f}" for v in 100 * w2.groupby(w2.index.month).mean()), flush=True)
    print("SPY excess all", round(252e2 * x[S0:].mean(), 1), "sr", round(st(x[S0:], 252)["sr"], 2))
