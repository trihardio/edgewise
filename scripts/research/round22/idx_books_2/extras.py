"""On top of the sooner Vote Book (band 3%): the growth veto with 20 deals to other companies; a change of directors as a reason not to sell; bigger bets on bigger targets; neural voters that look every 1, 2, 3 or 10 sessions. go(table)."""
from voters import *
from sooner2 import odds
def refill(X, W): a, b = W.sum(1), X.sum(1); return X * np.minimum(np.where(b > 0, a / np.maximum(b, 1e-9), 1), 1.25)[:, None]
def keep(W, m, a):
    X = W.copy()
    for t in range(a, len(W)): X[t] = np.where(m[t], np.maximum(W[t], X[t - 1]), W[t])
    return X / np.maximum(X.sum(1), 1)[:, None]
def go(w, parts="ABCD"):
    s = D(w); T, N = s.T, s.N; W = np.load(s.path / "W5i.npy").astype("float64"); acc = lambda X, cx=1., b=.03: s.account(X, band=b, cx=cx)["ret"]; base = acc(W); rng = np.random.default_rng(5); print(f"===== extras {w}"); line("sooner, band 3%", base)
    if "A" in parts:
        G = np.load(ME / "data/flag_growth.npy"); y0 = "2020-07-01"; b = base[y0:]; has = np.flatnonzero(np.isfinite(G).any(0))
        for q in (.1, .2, .3):
            with np.errstate(invalid="ignore"): m = G < q
            r = acc(refill(np.where(m, 0, W), W)); z = line(f"  growth lowest {q:.0%} out", r, base, y0); p, t = odds(r, base, y0); print(f"     redrawn history no gain {p:.0%}, t {t:.1f}, flagged share of the book {W[s.at(y0):][m[s.at(y0):]].sum() / W[s.at(y0):].sum():.1%}")
            if q == .2:
                y = []
                for _ in range(20): x = m.copy(); x[:, has] = m[:, rng.permutation(has)]; y.append(st(acc(refill(np.where(x, 0, W), W)), base, y0)["dsh"])
                print(f"     the same flags dealt to other companies (20): {np.mean(y):+.2f} sd {np.std(y):.2f} best {max(y):+.2f}, real beats {np.mean(np.array(y) < z['dsh']):.0%}"); line("     at double costs", acc(refill(np.where(m, 0, W), W), 2.), acc(W, 2.), y0); r.to_frame("ret").to_csv(ME / f"data/growth_{w}.csv", index_label="date")
        trials(f"growth on sooner {w}", 3, "growth veto on the sooner Vote Book")
    if "B" in parts:
        nt = pd.read_parquet(ME / "data/notices.parquet"); y0 = "2023-08-01"; a = s.at(y0)
        def win(kind, n, jj=None):
            m = np.zeros((T, N), bool); q = nt[nt.kind == kind]
            for d_, j in zip(q.d, q.j if jj is None else jj[q.j.to_numpy()]): m[d_:d_ + n, j] = True
            return m
        for kind in ("mgmt", "board"):
            for n in (20, 60):
                f = lambda m: st(acc(keep(W, m, a)), base, y0); r = f(win(kind, n)); y = [f(win(kind, n, rng.permutation(N)))["dsh"] for _ in range(8)]; print(f"  no sale for {n} sessions after a {kind} notice: dSh {r['dsh']:+.2f}, {r['cagr']:.1f}% a year; other companies' notices {np.mean(y):+.2f} best {max(y):+.2f}", flush=True)
        trials(f"keep {w}", 4, "no sale after a change of directors, on the sooner Vote Book")
    if "C" in parts:
        for p in (.5, 1.5, 2.):
            X = np.minimum(W ** p * (W.sum(1) / np.maximum((W ** p).sum(1), 1e-12))[:, None], .10); line(f"  target to the power {p}", acc(X), base)
        for c in (.07, .15): r = s.account(W, band=.03, cmax=c)["ret"]; line(f"  most {c:.0%} in one name", r, base)
        trials(f"power {w}", 5, "bigger bets on bigger targets")
    if "D" in parts:
        L = np.load(s.path / "IL.npy") if (s.path / "IL.npy").exists() else leaders_leg(s)[0]; np.save(s.path / "IL.npy", L)
        for e in (1, 2, 3, 5, 10):
            X = target(L, neural_leg(s, e)); m = sum(acc(X, 1., b) for b in (.02, .03, .04)) / 3; q = s.account(X, band=.03); line(f"  neural voters look every {e}", m, sum(acc(W, 1., b) for b in (.02, .03, .04)) / 3); print(f"       turnover {q['turn'][s.at('2011-01-01'):].mean() * 243:.1f}")
        trials(f"clock of the neural voters {w}", 4, "neural voters every 1, 2, 3, 10 sessions")
if __name__ == "__main__": go(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ABCD")
