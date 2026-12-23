"""The seller on its own: sell options with bought wings only when coins move as one AND options are dear. Rolling choice, luck, costs, SOL, fit with the nine."""
import op4
from op4 import *
F1 = pd.read_parquet(DD / "facts_one.parquet"); op4.F = F1; f = DD / "op6.pkl"; ALL = SELL + [("IB50/10", 14), ("-STDh", 7), ("-CS30/10", 7), ("-P25", 14)]
if not f.exists():
    W = {}
    for cm in (1., 2.):
        for c in ("BTC", "ETH", "SOL"):
            if c == "SOL" and "SOL" not in SG: SG["SOL"] = S.signals("SOL")
            Dx = SG[c]; fr = np.where(Dx.index.dayofweek == 4)[0]; W[c] = (fr, Dx.index.tz_localize(None).normalize(), DV(Dx).to_numpy())
            for s, T in ALL:
                u = np.zeros((len(fr), len(Dx)), np.float32); hd = s == "-STDh"
                for j, i in enumerate(fr): u[j] = S.series(c, [i], T, STR["-STD" if hd else s], hd, "T", hm=cm, fm=cm)[0].to_numpy()
                W[cm, c, s, T] = u
    pd.to_pickle(W, f)
W = pd.read_pickle(f); ramp = lambda p, a=.25, b=.75: np.clip((p - a) / (b - a), 0, 1)
def sell(sig, st=SELL, cm=1., coins=("BTC", "ETH"), dv=True, a=.25, b=.75, per=False):
    o = {}
    for c in coins:
        fr, ix, d = W[c]; w = np.nan_to_num(ramp(d[fr], a, b)) if dv else np.ones(len(fr)); g = None
        if sig is not None: g = ramp(sig.reindex(ix).to_numpy()[fr], a, b); w = np.minimum(w, np.nan_to_num(g))
        for k in st: o[k] = o.get(k, 0) + pd.Series(w @ W[(cm, c, *k)] / len(coins), ix)
    o = pd.DataFrame(o)["2021":"2026-12-21"] if "SOL" not in coins else pd.DataFrame(o)["2024-06":"2026-12-21"]; o.columns = o.columns.to_flat_index(); return o if per else o.mean(axis=1)
if __name__ == "__main__":
    ONE = op4.state(["corr30", "corrz", "corr90"]); 
    for nm, x in (("DVOL only", sell(None)), ("state only", sell(ONE, dv=False)), ("both keys", sell(ONE)), ("always", sell(None, dv=False)), ("both keys 2x costs", sell(ONE, cm=2.)), ("DVOL high, state LOW", sell(1 - ONE)), ("both keys SOL", sell(ONE, coins=("SOL",))), ("DVOL only SOL", sell(None, coins=("SOL",))), ("both keys SOL 2x", sell(ONE, coins=("SOL",), cm=2.))): log("seller", nm, x)
    q = sell(ONE, ALL, per=True)
    for k in q: log("seller", f"both keys {k[0]} {k[1]}", q[k], k in SELL and False)
    for a, b in ((.4, .9), (.5, .5001), (.1, .6), (.6, .6001)): log("seller", f"both keys ramp {a} {b:.2g}", sell(ONE, a=a, b=b))
    rng = np.random.default_rng(5); v = op4.state(["corr30", "corrz", "corr90"]).dropna(); s1 = stat(sell(ONE))["sr"]; z = np.array([stat(sell(pd.Series(np.roll(v.to_numpy(), rng.integers(60, len(v) - 60)), v.index)))["sr"] for _ in range(500)]); print(f"slid state: median {np.median(z):.2f} 95th {np.quantile(z, .95):.2f} real {s1:.2f} share above {np.mean(z >= s1):.3f}")
