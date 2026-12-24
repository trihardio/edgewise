"""Two honest looks at the Lean mix. 1: the rule on Binance alone from January to October 2023, before the first day round 20 used. 2: mixes nobody chose (equal parts of every exchange), against the live book, same days."""
from c3_one import *
import crowd as cr
sys.path.insert(0, str(RR / "round21/more_venues")); from p3lib import books as versions, VERS, rl
if __name__ == "__main__":
    a0, a1 = cr.d.searchsorted(pd.Timestamp("2022-12-05")), cr.d.searchsorted(pd.Timestamp("2023-10-31")); f = {}
    A, B_, S = (cr.V[f"B_{k}"] for k in ("ttp", "tta", "ls"))
    for m in (1, 3, 7): l, s = cr.rk(cr.sm(A - S, m)), cr.rk(cr.sm(A - B_, m)); f |= {("lean", m): l, ("size", m): s, ("both", m): cr.rk(l + s)}
    sg = {k: v[:a1 + 1] for k, v in f.items()}; av = np.zeros((a1 + 1, len(cr.C)), "float32"); r_ = cr.ret[:a1 + 1]; F_ = r_ - cr.net[:a1 + 1]
    versions(sg, r_, F_, cr.al[:a1 + 1], a0, each=lambda i, w: av.__iadd__(w / len(VERS))); b_ = cr.side / .0015 * .001
    for nm, k in (("", 1.), (", 2x costs", 2.)):
        h = np.zeros(av.shape[1]); out = []
        for t in range(a0, a1 + 1): w = np.where(cr.al[t], av[t], 0); g = (np.abs(w - h) > b_) | ((np.abs(w) < 1e-9) & (h != 0)); q = np.where(g, w, h); p = (q * cr.net[t]).sum() - k * (np.abs(q - h) * cr.side).sum(); out.append(p); h = q * (1 + cr.ret[t]) / (1 + p)
        x = pd.Series(out, cr.d[a0:a1 + 1]); line("Binance alone, Dec 2022 to Oct 2023" + nm, x); print("   by month", (x.resample("MS").sum() * 100).round(1).tolist())
    W = {s: np.load(ME / f"data/w_{s}.npz")["W"][sl].astype(float) for s in SETS}; BN = flags(); S0 = "2024-04"; b2, tn = go(W["BG_all"], "cost"); line("live lean, cost band", b2[S0:], None, tn); R = {"live": go(W["BG_all"])[0], "live_band": b2}
    M = {"B, G, O in thirds": ["B_all", "G_all", "O_all"], "all seven sets, any coin": [s for s in SETS if s.endswith("all")], "all fourteen sets": SETS, "the two paper accounts, half each": ["BG_all", "G_okx"], "BG_all and O_all": ["BG_all", "O_all"], "BG, GO, O": ["BG_all", "GO_all", "O_all"]}
    for nm, ss in M.items():
        X = sum(W[s] for s in ss) / len(ss)
        for tag, Y, k in (("", X, 1.), (" + do-not-hold", ban(X, BN), 1.), (" + do-not-hold, 2x costs", ban(X, BN), 2.)): y, tn = go(Y, "cost", k); R[nm + tag] = y; line(nm + tag, y[S0:], b2[S0:], tn)
    for s in ("BG_all", "G_okx"): y, tn = go(ban(W[s], BN), "cost"); R[s + "+ban"] = y; line(s + " + do-not-hold", y[S0:], b2[S0:], tn)
    sep = (R["BG_all+ban"] + R["G_okx+ban"]) / 2; line("two accounts, half each, not netted", sep[S0:], b2[S0:]); pd.DataFrame(R).to_parquet(ME / "data/c5.parquet")
    for bb in (.0005, .001, .002, .004): y, tn = go(ban((W["BG_all"] + W["G_okx"]) / 2, BN), "cost", b=side / .0015 * bb); line(f"two paper accounts, band {bb:.2%} per 0.15% of cost", y[S0:], b2[S0:], tn)
    # without the coins that made most
    X = ban((W["BG_all"] + W["G_okx"]) / 2, BN); i = (d >= S0); pnl = (X[i] * net[i]).sum(0); o = np.argsort(-pnl); print("best coins, points", [(cols[j], round(100 * pnl[j], 1)) for j in o[:10]], "all", round(100 * pnl.sum(), 1))
    for m in (3, 10): Y = X.copy(); Y[:, o[:m]] = 0; y, tn = go(Y, "cost"); line(f"without its {m} best coins (hindsight)", y[S0:], None, tn)
