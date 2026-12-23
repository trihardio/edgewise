"""Main book and reverse carry: each alone and both in one account, by account size. OKX lends a basic account today's limit in coins (data/okx_quota.csv), valued at the
price of the day; the main book takes at most 1% of a pair's daily volume. Rolling picks of roll.py and rev4.py; 2025 and 2026 only, the years both have."""
import pickle, numpy as np, pandas as pd, eng as E, rev2 as R, rev4, roll
def join(A, B, hold, rhold, m):
    n, k = A["gain"].shape[1], B["gain"].shape[1]; J = {}
    for f in ("name", "coin", "L", "S"): J[f] = np.concatenate([A[f].astype(object), B[f].astype(object)])
    for f in ("cost", "slip", "cap"): J[f] = np.concatenate([A[f], B[f]])
    for f in ("gain", "gap", "ok", "live", "up", "down", "ratio", "vol", "crash", "hit"): J[f] = np.concatenate([A[f], B[f]], 1)
    J["rho"] = A["rho"]; J["mult"] = np.r_[np.ones(n), np.full(k, m)]; return J
if __name__ == "__main__":
    R.okx(); tb = R.tb; q = pd.read_csv(E.D / "okx_quota.csv").set_index("coin").quota
    B = rev4.arrays(rev4.open_market()); s1 = R.sig(B, ("okx",), 1)
    B["vol"] = np.stack([(E.P("spot", "o")[c] * q.get(c, 0.0)).to_numpy() for c in B["coin"]], 1).astype(np.float32) / .01        # run() takes 1% of vol
    perps = ("bn", "by", "hl"); A = roll.arrays(perps=perps); g = pickle.load(open(E.D / "grid.pkl", "rb")); _, pick = roll.chain(g); S = {"s7": E.lay(A, E.simple(perps, 7)), "s14": E.lay(A, E.simple(perps, 14))}
    J = join(A, B, 20, 3, 2.0); print("main picks", {y: pick[y] for y in (2025, 2026)})
    for a in (None, 5e3, 1e4, 2e4, 5e4, 1e5, 2.5e5):
        r = E.run(B, s1, tb, "2025-01-01", R.END, slots=5, hold=3, leave=.5, aum=a)
        m, c = [], []
        for y in (2025, 2026):
            s, sl, h, l, sw = pick[y]
            m.append(E.run(A, S[s], tb, "2024-07-01", R.END, slots=sl, hold=h, leave=l, swap=sw, aum=a)[0][str(y)])
            c.append(E.run(J, np.concatenate([S[s], s1 * 3 / h], 1), tb, "2024-07-01", R.END, slots=sl, hold=h, leave=l, swap=sw, aum=a)[0][str(y)])
        m, c = pd.concat(m), pd.concat(c); t = f"account {a or 'no limit'}"
        R.line(t + " reverse", r[0]); print("   money at work", round(float(r[1].mean()), 3)); R.line(t + " main", m); R.line(t + " both", c)
        if a in (1e4, 1e5): c.to_frame("ret").assign(main=m, rev=r[0]).to_parquet(E.D / f"combo_{int(a)}.parquet")
