"""Crowd Fade as one netted account: each January the 20 best of 720 versions by Sharpe on earlier days (from 2022), equal parts. With the do-not-hold list, 2x costs, a day late, shuffled coins, and beside the live lean on the same days. Then: does scaling to a steady swing help any coin book?"""
from c4_crowd import *
import c3_one as c3
from books import load, ride
def flags_():
    F = pd.read_parquet(RR / "round21/vetoes/data/coin_flags.parquet"); F = F[F.kind.isin(["borrow", "unlock30d5"])]; pos = {}
    for i, c in enumerate(C): pos.setdefault(c3.bare(c), []).append(i)
    B = np.zeros(ret.shape, bool)
    for q in F.itertuples():
        for j in pos.get(c3.bare(q.coin), ()):
            if q.d0 >= d[0]: t = d.searchsorted(q.d0); B[t:t + int(q.n), j] = True
    return B
def save(x, nm): x.rename("ret").rename_axis("date").to_csv(ME / f"returns_{nm}.csv", float_format="%.8f")
if __name__ == "__main__":
    A = pd.read_parquet(ME / "data/c4.parquet"); s0 = d.searchsorted(pd.Timestamp("2023-01-01")); W = np.zeros(ret.shape); ALL = {}
    for y in range(2023, 2027):
        p = A[:f"{y - 1}-12-30"]; g = [c for c in A if c.split("|")[0] != "G" or y >= 2025]; t = (p[g].mean() / p[g].std()).nlargest(20).index; m = d.year == y; v = 0
        for c in t:
            nm, n_, nt, c_, h_ = c.split("|"); v = v + sm(pd.DataFrame(bk(signal(SETS[nm], int(n_), int(nt)), 1, float(c_), .1)), int(h_)).to_numpy() / 20
        W[m] = v[m]
    np.save(ME / "data/w_crowd.npy", W.astype(np.float32)); BN = flags_(); WB = c3.ban(W, BN); f = lambda X, k=1.: pd.Series(acct_c(X, s0, end, k)[0], d[s0:end] + pd.Timedelta(days=1))
    lv = pd.read_csv(ME / "data/returns_base_big_money_lean_live.csv", index_col=0, parse_dates=True).ret; th = pd.read_csv(ME / "returns_lean_all_exchanges.csv", index_col=0, parse_dates=True).ret; x = f(W); xb = f(WB); from_ = lambda s: s[s.index.intersection(lv.index)]
    import z1_final as z1
    z1.full("Crowd Fade, one account", x); z1.full("  + do-not-hold", xb, x); z1.full("  + do-not-hold, 2x costs", f(WB, 2.)); z1.full("  + do-not-hold, a day late", f(np.vstack([WB[:1] * 0, WB[:-1]])), xb); save(xb, "crowd_fade")
    line("live lean, same days", from_(lv)); line("Crowd Fade on those days", from_(xb), lv); print("correlation with the live lean", round(from_(xb).corr(lv), 2), "with Lean All Exchanges", round(from_(xb).corr(th), 2)); q = from_(xb); mix = (q / q.std() + th / th.std()) / 2 * th.std(); line("half Crowd Fade, half Lean All Exchanges, equal risk", mix, th)
    r = np.random.default_rng(1); z = []
    for _ in range(40):
        Y = np.zeros(W.shape)
        for t in range(s0, end):
            if t % 5 == 0 or t == s0: pm = r.permutation(W.shape[1])
            i = np.flatnonzero(M[t] & al[t]); Y[t, i[np.argsort(pm[i])]] = WB[t, i]
        o = sum(Y[s0:end] * net[s0:end], start=0) if False else (Y[s0:end] * net[s0:end]).sum(1); z.append(st(pd.Series(o))["sr"])
    print(f"luck, weights on other coins, before costs: Sharpe {np.mean(z):.2f} on average, best of 40 {max(z):.2f}; the book before costs {st(pd.Series((WB[s0:end] * net[s0:end]).sum(1)))['sr']:.2f}")
    pn = (WB[s0:end] * net[s0:end]).sum(0); o = np.argsort(-pn); print("best coins", [(C[j], round(float(100 * pn[j]), 1)) for j in o[:6]], "total", round(100 * pn.sum(), 1))
    for m in (3, 10): Y = WB.copy(); Y[:, o[:m]] = 0; z1.full(f"without its {m} best coins (hindsight)", f(Y))
    # steady swing: today's weights over the last 60 closed days, target 15%, at most 2x, smoothed 5 days
    for b in ("lean", "miner", "picker_avg", "flow_machine"):
        B = load(b); cl = np.vstack([np.zeros((1, B["ret"].shape[1])), B["ret"][:-1]]); V_ = vt(B["W"], cl, .15, 2.); bj_ = B["side"] / .0015 * .001 if b in ("lean", "miner") else None; k = dict(bj=bj_) if bj_ is not None else {}; x0, _ = ride(B, **k); x1, tn = ride(B, W=V_, **k); line(f"{b}: base", x0); line(f"{b}: steady swing", x1, x0, tn)
