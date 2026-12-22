"""The fixed rule on 2018 to June 2020 spot, against random coins under their EMA200 at the same bars."""
import eng; from eng import *
eng.T0 = pd.Timestamp("2017-07-01", tz="UTC"); D = load("data/spot.npz"); D["b"] = 0; D["syms"] = [str(i) for i in range(D["O"].shape[1])]; D["F"] = np.zeros_like(D["O"])
rsi, E = indicators(D["C4"]); rk = ranks(D["QV"], skip=0); S = signals(D["C4"], rsi, E[200], rk); q = lambda r: stat(r["2018":"2020-06-30"])["sharpe"]
real = q(run(D, S)[0]); g = np.random.default_rng(3); C = D["C4"]; i0 = S[0] // 4 - 1; pool = [np.flatnonzero((rk[min(h // 24, len(rk) - 1)] <= 40) & (C[i] < E[200][i])) for h, i in zip(S[0], i0)]; x = []
for _ in range(60):
    j = np.array([g.choice(p) for p in pool]); x.append(q(run(D, (S[0], j, rk[S[0] // 24, j]))[0]))
print("spot 2018-20 fixed Sharpe %.2f; random mean %.2f, 95%% %.2f, share at or above %.2f; signals %d" % (real, np.mean(x), np.quantile(x, .95), np.mean(np.array(x) >= real), len(S[0])))
