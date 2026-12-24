"""Report rank, bond notices and director notices inside the books. Each flag is judged by the same books with and without it: 96 Leaders rules, Neural Three and Ten on five start days, the Vote Book; against the same flags dealt to other companies. veto.py new"""
from n3 import *
T, N = s.T, s.N; cand = order(smp, np.array(s.g("lead")), 60); LS = [v for v in LV if v[0] in (.85, .9) and v[1] in (0, 2) and v[2] in (5, 10) and v[3] == 0]; sc = SC["net+strength"]; rk = ranks(sc, np.isfinite(sc)); W = np.load(s.path / "W5.npy").astype("float64"); held = W > 0
O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); r = np.zeros_like(O); r[:-2] = np.clip(O[2:] / O[1:-1] - 1, -.5, .6); r = np.nan_to_num(r)      # r[t]: what a decision at the close of t earns from the next open to the one after
G = {k: np.load(ME / f"data/flag_{k}.npy") for k in ("growth", "broad", "cheap", "quality")}; nt = pd.read_parquet(ME / "data/notices.parquet")
def win(kind, n):
    m = np.zeros((T, N), bool)
    for d_, j in zip(*nt[nt.kind == kind][["d", "j"]].to_numpy().T): m[d_:d_ + n, j] = True
    return m
def sh(x): return x.mean() / x.std() * 243 ** .5
def held_test(M, y0, y1="2026-12-14"):
    """flagged against unflagged names among those the Vote Book wants, a day, equal weight"""
    f, c = held & M, held & ~M; nf, nc = f.sum(1), c.sum(1); x = pd.Series(np.where((nf > 0) & (nc > 0), np.where(f, r, 0).sum(1) / np.maximum(nf, 1) - np.where(c, r, 0).sum(1) / np.maximum(nc, 1), np.nan), s.days)[y0:y1]; y = x.groupby(x.index.year).mean() * 24300; return f"held and flagged {nf[s.at(y0):].mean():.1f} a day, yearly gap {24300 * x.mean():+.0f}% t {x.mean() / x.std() * x.count() ** .5:+.1f} | {y.round(0).to_dict()}"
def suite(M, y0, ex, cx=1.):
    """yearly return and Sharpe of each family, mean over its members"""
    v = np.where(M, 2 if ex else 1, 0) if M is not None else None; o = {}
    q = [s.leaders(l, cand, a=y0, cx=cx, veto=v)["ret"][y0:] for l in LS]; o["leaders"] = q
    for n_, K, keep in (("neural3", 3, 12), ("neural10", 10, 40)): o[n_] = [x[y0:] for x in books(sc, rk, None if M is None else ~M, K, keep, cx, M if M is not None and ex else None)]
    w = W if M is None else np.where(M, 0, W) if ex else W.copy()
    if M is not None and not ex:
        for t in range(s.at(y0) - 1, T): w[t] = np.where(M[t], np.minimum(w[t], w[t - 1]), w[t])
    if M is not None: a, b = W.sum(1), w.sum(1); w = w * np.minimum(np.where(b > 0, a / np.maximum(b, 1e-9), 1), 1.25)[:, None]
    o["vote"] = [s.account(w, a=y0, cx=cx)["ret"][y0:]]; return o
def diff(A, B): return {k: (np.mean([st(x, None, "2000")["cagr"] - st(y, None, "2000")["cagr"] for x, y in zip(A[k], B[k])]), np.mean([sh(x) - sh(y) for x, y in zip(A[k], B[k])]), np.mean([sh(x) > sh(y) for x, y in zip(A[k], B[k])])) for k in B}
def show(n, d_): print(f"{n:28s} " + " | ".join(f"{k} {a:+.1f}pt {b:+.2f} ({c:.0%})" for k, (a, b, c) in d_.items()), flush=True)
if __name__ == "__main__":
    rng = np.random.default_rng(4); n = 0; warnings = None
    print("gain in yearly return, in Sharpe, share of members better")
    for y0, FLAGS in (("2020-07-01", {f"{k} lowest {q:.0%}": (k, q) for k in G for q in ((.1, .2, .3, .4) if k in ("growth", "broad") else (.2, .4))}), ("2023-08-01", {f"{k} notice, {w_} sessions": (k, w_) for k in ("bond", "mgmt", "board") for w_ in (20, 60)})):
        B = suite(None, y0, False); print(f"base from {y0}: " + " | ".join(f"{k} {np.mean([st(x, None, '2000')['cagr'] for x in v]):.1f}% {np.mean([sh(x) for x in v]):.2f}" for k, v in B.items()))
        for nm, (k, q) in FLAGS.items():
            with np.errstate(invalid="ignore"): M = G[k] < q if k in G else win(k, q)
            print(nm, "|", held_test(M, y0))
            for ex in (False, True):
                show("  no buy" if not ex else "  no buy + sell", diff(suite(M, y0, ex), B)); n += 1
                if q in (.2, 60) and k in ("growth", "broad", "bond"):
                    hs = np.flatnonzero(M.any(0)) if k not in G else np.flatnonzero(np.isfinite(G[k]).any(0)); pl = np.flatnonzero(pool[s.at(y0):].any(0)); z = []
                    for _ in range(12):
                        P_ = np.zeros_like(M); P_[:, (rng.permutation(hs) if k in G else rng.choice(pl, len(hs), replace=False))] = M[:, hs]; z.append(diff(suite(P_, y0, ex), B))
                    print("     dealt to others: " + " | ".join(f"{b} {np.mean([x[b][1] for x in z]):+.2f} best {max(x[b][1] for x in z):+.2f}" for b in B), flush=True)
    trials("veto", n, "report ranks, bond and director notices as veto or sale inside four book families")
