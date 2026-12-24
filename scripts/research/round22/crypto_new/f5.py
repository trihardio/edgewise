"""Gate Crowd Book as it would be traded: four facts, top 100 coins, fifths, 14 daily sleeves held as sold. Stops, costs, delays, leave-outs, shuffled labels, per-trade numbers."""
from f3 import *
sys.path.insert(0, str(RS / "round21/calm_coins")); import lib as CL
PP = CL.perps(); a0 = pd.DatetimeIndex(PP.idx).tz_localize(None).searchsorted(P.idx[0])
for k in ("o", "h", "c", "qv", "fp", "ret", "med", "age"): setattr(PP, k, getattr(PP, k)[a0:])
PP.idx = PP.idx[a0:]; s14 = sig(14)
def comp(u, ks=("forced", "per_head", "oi_vol", "fade_crowd")): X = facts(u); return np.where(u & ~np.isnan(s14), sum(X[k] for k in ks), np.nan)
def held(W, nm, **kw): y = CL.run(PP, W, H=14, K=14, **kw); y = pd.Series(np.asarray(y, float), P.idx)[m]; s = rep(y, nm); log([["gate_crowd_held", nm, round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""]]); return y
if __name__ == "__main__":
    F = comp(U); W = sleeves(F, U, 1); y = held(W, "four facts, held as sold"); y.rename("ret").rename_axis("date").to_csv(D / "tmp_held.csv")
    held(W, "  short stop +50%", stop=.5); held(W, "  2x costs", k=2.0); held(np.vstack([np.zeros((1, W.shape[1])), W[:-1]]), "  a day late")
    held(sleeves(comp(U, ("forced", "per_head", "fade_crowd")), U, 1), "without open interest for volume"); held(sleeves(comp(U, ("forced", "fade_crowd")), U, 1), "forced side + fade crowd")
    for nm, u in (("top 50", P.uni(50)), ("ranks 51-200", P.uni(200) & ~P.uni(50)), ("no memes", P.uni(100, memes=False))): held(sleeves(comp(u), u, 1), nm)
    pc = (sleeves(F, U, 14) * P.net)[m].sum(0); top = np.argsort(-pc)[:5]; G = F.copy(); G[:, top] = np.nan; print([P.cols[i] for i in top], (pc[top] * 100).round(1)); held(sleeves(G, U, 1), "without its 5 best coins")
    # one trade = one coin in one daily sleeve, 14 days
    q = P.ret - P.fp; f14 = np.full(P.ret.shape, np.nan); r0 = np.nan_to_num(P.ret); 
    cs = np.vstack([np.zeros((1, r0.shape[1])), np.cumsum(np.log1p(np.clip(r0, -.999, None)), 0)]); fs = np.vstack([np.zeros((1, r0.shape[1])), np.cumsum(P.fp, 0)]); H = 14; n = len(r0) - H; f14[:n] = np.exp(cs[H:H + n] - cs[:n]) - 1 - (fs[H:H + n] - fs[:n])
    t = np.where(W != 0, np.sign(W) * f14 - 2 * P.side, np.nan)[m]; v = t[~np.isnan(t)]; print("trades", len(v), "won", round(100 * (v > 0).mean(), 1), "% mean", round(100 * v.mean(), 2), "% avg win", round(100 * v[v > 0].mean(), 1), "avg loss", round(100 * v[v < 0].mean(), 1), "long mean", round(100 * np.nanmean(np.where(W[m] > 0, t, np.nan)), 2), "short mean", round(100 * np.nanmean(np.where(W[m] < 0, t, np.nan)), 2), "independent 14-day blocks", int(m.sum() / 14))
    rng = np.random.default_rng(2); nul = []
    for k in range(40):
        G = np.full(F.shape, np.nan); live = np.flatnonzero((~np.isnan(F)).any(0)); pr = rng.permutation(live); G[:, live] = F[:, pr]; G = np.where(U, G, np.nan); n1, *_ = book(P, sleeves(G, U, 14)); nul.append(st(n1[m])["sh"])
    print("labels shuffled between coins, net Sharpe 5/50/95/max", np.round([*np.percentile(nul, [5, 50, 95]), max(nul)], 2))
