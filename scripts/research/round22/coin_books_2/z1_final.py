"""The changed books, their return files and their checks. Costs: 0.05% fee, 2 / 10 bps, 1% on memecoins, real funding, every resize.
Lean All Exchanges = a third each of the 243-version lean read on Binance, Gate and OKX, one account, do-not-hold list, band in proportion to cost. Nothing in it is chosen from the past, except the band in the rolling chain."""
from c3_one import *
from books import load, ride
def save(x, nm, to=ME): x.rename("ret").rename_axis("date").to_csv(to / f"returns_{nm}.csv", float_format="%.8f")
def share(x): return "green days {:.0f}%, weeks {:.0f}%, months {:.0f}%, worst day {:.1f}%".format(*(100 * (q > 0).mean() for q in (x, x.resample("W").sum(), x.resample("ME").sum())), 100 * x.min())
def full(nm, x, base=None):
    line(nm, x, base); y = x.groupby(x.index.year).sum().idxmax(); w = x[x.index.year != y]; print(f"      {share(x)} | without {y}: {st(w)['cagr']:.1f}%, Sharpe {st(w)['sr']:.2f} | without best 10 days {st(x.drop(x.nlargest(10).index))['cagr']:.1f}%", flush=True)
if __name__ == "__main__":
    W = {s: np.load(ME / f"data/w_{s}.npz")["W"][sl].astype(float) for s in SETS}; BN = flags(); S0 = "2024-04"; MIX = {"thirds": (W["B_all"] + W["G_all"] + W["O_all"]) / 3, "two accounts": (W["BG_all"] + W["G_okx"]) / 2, "live": W["BG_all"]}; R = {}
    # rolling chain: every half year the band (five sizes) with the best Sharpe so far; everything else is fixed
    BD = (0., .0005, .001, .002, .004); D1 = {}
    for m, X in MIX.items():
        Y = ban(X, BN) if m != "live" else X
        for q in BD: D1[m, q] = go(Y, "cost", b=side / .0015 * q)[0]; D1[m, q, 2] = go(Y, "cost", 2., side / .0015 * q)[0]
    live = D1["live", 0.]
    for m in MIX:
        for k in ((), (2,)):
            A = pd.DataFrame({q: D1[(m, q, *k)] for q in BD}); pts = [q for q in pd.date_range("2024-07-01", A.index[-1], freq="MS") if q.month in (1, 7)]; out, pk = [], []
            for u, v in zip(pts, pts[1:] + [A.index[-1] + pd.Timedelta(days=1)]): p = A[S0:u - pd.Timedelta(days=2)]; c = (p.mean() / p.std()).idxmax(); pk.append(c); out.append(A[c][u:v - pd.Timedelta(days=1)])
            x = pd.concat(out); R[m + "2x" * bool(k)] = x; full(f"{m}, rolling band{', 2x costs' if k else ''}", x, (D1["live", 0., 2] if k else live)[x.index]); print("      bands", pk)
    full("live lean as it trades now", live["2024-07":]); save(R["thirds"], "lean_all_exchanges"); save(R["two accounts"], "lean_two_accounts_in_one"); save(live["2024-07":], "base_big_money_lean_live", ME / "data"); save(R["live"], "big_money_lean_cost_band", ME / "data")
    x = go(ban(np.vstack([np.zeros((1, ret.shape[1])), MIX["thirds"][:-1]]), BN), "cost")[0]["2024-07":]; full("thirds, a day late", x, live[x.index])
    # luck: the same weights moved to other member coins of the day
    M = L["M"][sl]; X = ban(MIX["thirds"], BN); rng = np.random.default_rng(1); z = []
    for _ in range(60):
        Y = np.zeros(X.shape); perm = None
        for t in range(len(X)):
            i = np.flatnonzero(M[t] & al[t])
            if t % 5 == 0 or perm is None: perm = rng.permutation(X.shape[1])      # one shuffle for five days keeps the turnover near the book's own
            o = i[np.argsort(perm[i])]; Y[t, o] = X[t, i]
        z.append(st(go(Y, "cost", 0.)[0]["2024-07":])["sr"])
    print(f"luck, weights on other coins, costs left out: Sharpe {np.mean(z):.2f} on average, best of 60 {max(z):.2f}; the book without costs {st(go(X, 'cost', 0.)[0]['2024-07':])['sr']:.2f}")
    b = net[:, cols.index("BTCUSDT")]; b = pd.Series(b, d)["2024-07":]; line("bitcoin held at the same swings", b * R["thirds"].std() / b.std())
    pnl = (X * net)[d >= "2024-07"].sum(0); o = np.argsort(-pnl); print("best coins", [(cols[j], round(100 * pnl[j], 1)) for j in o[:6]], "total", round(100 * pnl.sum(), 1))
    for m in (3, 10): Y = X.copy(); Y[:, o[:m]] = 0; full(f"thirds without its {m} best coins (hindsight)", go(Y, "cost")[0]["2024-07":])
    for lev in (2, 3): x = R["thirds"] * lev; q = R["thirds"].to_numpy() * lev; g = np.random.default_rng(2); i = (g.integers(0, len(q) - 20, (4000, 19))[:, :, None] + np.arange(20)).reshape(4000, -1)[:, :365]; e = np.cumprod(1 + q[i], 1); h = np.cumprod(1 + q[i] - .5 * q.mean(), 1); line(f"thirds at {lev}x", x); print(f"      chance of losing half within a year {(e.min(1) < .5).mean():.3f}, with half the edge gone {(h.min(1) < .5).mean():.3f}")
    # Miner All with the band, from its own January choice of the band
    B = load("miner"); A = pd.DataFrame({q: ride(B, bj=B["side"] / .0015 * q)[0] for q in BD}); A2 = pd.DataFrame({q: ride(B, bj=B["side"] / .0015 * q, k=2.)[0] for q in BD});
    for nm, F in (("", A), (", 2x costs", A2)):
        out, pk = [], []
        for y in range(2023, 2027): p = F[:f"{y - 1}-12-30"]; c = (p.mean() / p.std()).idxmax(); pk.append(c); out.append(F[c][str(y)])
        x = pd.concat(out); full(f"Miner All, rolling band{nm}", x, F[0.][x.index]); print("      bands", pk)
        if not nm: save(x, "miner_all_cost_band", ME / "data"); save(F[0.][x.index], "base_miner_all_live", ME / "data")
