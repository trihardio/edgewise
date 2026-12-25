"""Is it Bybit's information? Same comparison with one band for old and new, averaged over the five bands; Gate alone; Binance half with no crowd at all; 24 shuffles of Bybit's values among coins."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from y1 import *
f = {"G": facts("G", [Gl])}; gz = np.load(D / "y1.npz"); w = {k: gz[k].astype(float) for k in gz.files}; OLD, NEW, BOTH = w["live: B+G and G on OKX"], w["same, Bybit crowd for B"], w["same, both crowds for B"]; bw = w["lean Binance"]
def runs(W, c=1.): return {b: V.account(V.ban(W, bad), b, c, s0=V.days.get_loc(pd.Timestamp("2023-11-01")))["2023-11":] for b in V.BANDS}
o, o2 = runs(OLD), runs(OLD, 2.)
def gain(x, b, a="2024-07"): return pd.concat([(x[k][a:] * b[k][a:].std() / x[k][a:].std() - b[k][a:]) for k in V.BANDS], axis=1).mean(axis=1)
def rep(nm, W, two=True): x = runs(W); e, e1 = gain(x, o), gain(x, o, "2023-11"); t2 = f" 2x {gain(runs(W, 2.), o2).mean()*36500:+.1f}" if two else ""; print(f"{nm:40s} Sharpe over bands {np.mean([sh(v['2024-07':]) for v in x.values()]):.2f} (old {np.mean([sh(v['2024-07':]) for v in o.values()]):.2f}) | gain {e.mean()*36500:+.1f} t {tst(e):.1f} | from Nov 2023 {e1.mean()*36500:+.1f} t {tst(e1):.1f}{t2} | " + " ".join(f"{k%100}:{100*v.sum():+.1f}" for k, v in e1.groupby(e1.index.year)), flush=True); return e.mean() * 36500
rep("Bybit crowd", NEW); rep("both crowds", BOTH); rep("Gate alone (all coins and OKX's)", (w["lean Gate"] + np.load(V.H / "data/w.npz")["Gx"]) / 2); rep("+ Bybit fade, a quarter", OLD * .75 + w["fade Bybit crowd"] * .25)
fb = facts("B", [Bl]); sz = {k: (fb[("size", k[1])] if k[0] != "lean" else np.full(Y.shape, np.nan)) for k in fb}; rep("Binance half: size only, no crowd", (b81({k: V.rk(fb["size", k[1]] + f["G"][k]) for k in fb}) + gx) / 2)
rng = np.random.default_rng(1); nl, ns = [], []
sY = np.where(Y > 0, Y, np.nan)
for i in range(24):
    p = rng.permutation(Y.shape[1]); q = sY[:, p]; med_ = np.nanmedian(sY, 1, keepdims=True); Yp = np.where(sY > 0, np.where(q > 0, q, med_), np.nan); W1 = b81(facts("B", [Yp])); x = V.account(V.ban(W1, bad), .001); ns.append(sh(x["2022":])); 
    if i < 16: z = runs((b81(s(facts("B", [Yp]), f["G"])) + gx) / 2); nl.append(gain(z, o).mean() * 36500)
print("shuffled Bybit in the whole lean: gain median", round(np.median(nl), 1), "max", round(max(nl), 1), "| Binance half alone since 2022, Sharpe: shuffled median", round(np.median(ns), 2), "max", round(max(ns), 2), "real Bybit", round(sh(V.account(V.ban(w["lean Binance tops, Bybit crowd"], bad), .001)["2022":]), 2), "Binance's own", round(sh(V.account(V.ban(bw, bad), .001)["2022":]), 2), "fade Bybit alone", round(sh(V.account(V.ban(w["fade Bybit crowd"], bad), .001)["2022":]), 2), "fade Binance alone", round(sh(V.account(V.ban(w["fade Binance crowd"], bad), .001)["2022":]), 2))
