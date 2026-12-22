"""What carries the life-high sleeve: coins, bans, delay, costs, random entries, the spot and Coinbase coin sets with the same frozen picks."""
from lab import *
import sys
Da = pd.read_parquet("data/sw_ath_perp.parquet"); ma = pd.read_pickle("data/sw_ath_perp.pkl"); _, PK = rolling(Da, 2022, k=20, how="sharpe")
KEYS = "N k units kk age agemax top reg flt risk maxpos cap".split(); cf = lambda i: {q: (v.item() if hasattr(v, "item") else v) for q, v in ma.loc[int(i), KEYS].items()}  # noqa: E731
def chain(M, hook=None, **kw):
    xs, ts, fa = [], [], M.feat
    if hook is not None: M.feat = lambda n: fa(n) * hook if n == "ath" else fa(n)
    for y, b in PK.items():
        on = M.idx.year == y
        for j, i in enumerate(b):
            x, t, g = run(M, **{**cf(i), **kw}); xs.append((y, x[on])); t["y"] = M.idx[np.minimum(t.in_.astype(int), len(M.idx) - 1)].year; ts.append(t[t.y == y])
    M.feat = fa
    return pd.concat([sum(x for yy, x in xs if yy == y) / len(PK[y]) for y in PK]), pd.concat(ts)
def line(n, x): s = stat(x); print(f"{n:30}", {a: round(float(b), 2) for a, b in s.items()}, years(x), flush=True)
if __name__ == "__main__":
    M = Mkt("perp"); x, t = chain(M); line("perp frozen picks", x)
    for y in PK: print("  ", y, pd.DataFrame([cf(i) for i in PK[y]]).astype(str).agg(lambda s: s.value_counts().index[0]).to_dict())
    t["c"] = [M.cols[int(i)].split(":")[1] for i in t.coin]; g = t.groupby(["y", "c"]).pnl.sum() / 20
    for y in PK: z = g[y].sort_values(ascending=False); print("  ", y, "coins", len(z), "top:", z.head(4).round(2).to_dict(), "all others", round(z[4:].sum(), 2))
    tot = t.groupby("coin").pnl.sum().sort_values(ascending=False)
    for n in (1, 3, 5, 10): h = np.ones(len(M.cols), np.float32); h[tot.index[:n].astype(int)] = 0; line(f"without its best {n} coins", chain(M, h[None, :])[0])
    A = M.age.to_numpy(); el = ((A >= 30) & (A <= 365) & M.atr.notna().to_numpy()); real = M.feat("ath") > 0; out = []
    day = real.sum(1); L0, S0 = M.brk(10); base = M.brk; rng = np.random.default_rng(3)
    for r in range(30):                                                  # same number of signals on the same days, random young coins
        sig = np.zeros(el.shape, bool); cnt = (real & L0).sum(1)
        for d in np.nonzero(cnt)[0]:
            c = np.nonzero(el[d])[0]
            if len(c): sig[d, rng.choice(c, min(cnt[d], len(c)), replace=False)] = True
        M.brk = lambda N, s=sig: (s, S0); fa = M.feat; M.feat = lambda n: np.ones(el.shape, np.float32) if n == "ath" else (np.full(el.shape, 9, np.float32) if n == "vsurge" else fa(n))
        s = stat(chain(M)[0]); out.append((float(s["cagr"]), float(s["sr"]))); M.brk = base; M.feat = fa
    o = np.array(out); print("random young coins, same days (30): cagr mean", o[:, 0].mean().round(), "p95", np.percentile(o[:, 0], 95).round(), "max", o[:, 0].max().round(), "| sharpe mean", o[:, 1].mean().round(2), "max", o[:, 1].max().round(2))
    for kind in ("spotx", "cb"): line(kind + " same picks", chain(Mkt(kind))[0])
