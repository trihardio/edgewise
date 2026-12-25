"""Lead 1 again: positions of live books made up to 50% bigger or smaller by the Gate crowd score. Three clean facts (no open interest for volume), the strict score (facts chosen each January), and a rolling choice among versions. Memecoins 1% a side."""
from c import *
import itertools
sys.path[:0] = [str(CB), str(RS / "round22/review_coin_books_2")]
import books as BK
Z = np.load(D / "gate.npz"); idx = pd.DatetimeIndex(Z["idx"]); cols = [str(x) for x in Z["cols"]]
def strip(c):
    b = c.removesuffix("USDT")
    for p in ("1000000", "1000"):
        if b.startswith(p): return b[len(p):]
    return b[2:] if b.startswith("1M") and len(b) > 5 else b
pos = {c: i for i, c in enumerate(cols)}; pos |= {strip(c): i for c, i in pos.items()}
def key(c): c = c.replace("-SWAP", "").replace("-USDT", "USDT").replace("_USDT", "USDT"); return pos.get(c, pos.get(strip(c if c.endswith("USDT") else c + "USDT")))
rk = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy(); K3 = ("forced", "per_head", "fade_crowd"); F3 = {k: Z[k + "_200"].astype(float) for k in K3}
SC = {"+".join(c): rk(sum(F3[k] for k in c)) for n in (1, 2, 3) for c in itertools.combinations(K3, n)}; SC["strict"] = rk(Z["S_J_200"]); ALL3 = "+".join(K3)
def rule(W, r, th): r = np.nan_to_num(r, nan=.5); return W * np.where(W > 0, 1 + th * (2 * r - 1), 1 - th * (2 * r - 1))
def lean2():
    import lib as V
    w = np.load(V.H / "data/w.npz"); W = V.ban((w["BG"].astype(float) + w["Gx"]) / 2, w["bad"]); return V, W
def book(b):
    """returns fn(score or None, th, cost) -> daily returns, coin columns, days"""
    if b == "lean_two":
        V, W = lean2(); d = V.days; cs = V.C; s0 = d.get_loc(pd.Timestamp("2023-11-15"))
        def run(R, th, k=1.): return V.account(W if R is None else rule(W, R, th), .001, k, s0=s0)
    else:
        B = BK.load(b); d = B["d"]; cs = B["cols"]; m = d >= "2023-11-15"; W = B["W"][m]
        def run(R, th, k=1.): return pd.Series(BK.acct(W if R is None else rule(W, R[m], th), B["ret"][m], B["net"][m], B["al"][m], B["side"], band=B["band"], k=k)[0], d[m])
    j = [key(c) for c in cs]; ok = np.array([q is not None for q in j]); td = idx.get_indexer(d)
    def place(rk_): R = np.full((len(d), len(cs)), np.nan); R[np.ix_(td >= 0, ok)] = rk_[np.ix_(td[td >= 0], [q for q in j if q is not None])]; return R
    return run, place
def eq(y, b): """gain at equal swings, scale fixed on the whole span"""; return y * b.std() / y.std() - b
if __name__ == "__main__":
    rng = np.random.default_rng(3); rows = []; OUT = {}
    for b in sys.argv[1:] or ["lean_two", "miner", "picker_avg", "flow", "flow_machine", "ml_book"]:
        run, place = book(b); b0 = run(None, 0)["2024":]; b2 = run(None, 0, 2.)["2024":]; line(b, b0, b2); V = {}
        def show(nm, y, y2=None, extra=""):
            e = eq(y, b0); g = f" 2x {eq(y2, b2).mean()*36500:+.1f}" if y2 is not None else ""; print(f"   {nm:32s} {st(y)['cagr']:5.1f}% Sh {st(y)['sh']:.2f} dd {st(y)['dd']:4.1f} | gain {e.mean()*36500:+5.1f} t {tst(e):.1f}{g} | " + " ".join(f"{k%100}:{100*x.sum():+.0f}" for k, x in e.groupby(e.index.year)) + extra, flush=True); rows.append(["tilt", f"{b}|{nm}", round(st(y)["cagr"], 1), round(st(y)["sh"], 2), round(st(y)["dd"], 1), round(e.mean() * 36500, 1)])
        for s in SC:
            R = place(SC[s])
            for th in (.25, .5, 1.): V[s, th] = run(R, th)["2024":]
        for s in (ALL3, "strict", *K3): show(f"{s if s != ALL3 else 'three facts'} .5", V[s, .5], run(place(SC[s]), .5, 2.)["2024":] if s in (ALL3, "strict") else None)
        show("strict 1.0", V["strict", 1.]); show("three facts 1.0", V[ALL3, 1.])
        X = pd.DataFrame({k: v for k, v in V.items() if k[0] != "strict"}); X.columns = [f"{a}|{t}" for a, t in X.columns]; X["none|0"] = b0; parts = []
        for a, z in (("2024-07-01", "2025-01-01"), ("2025-01-01", "2025-07-01"), ("2025-07-01", "2026-01-01"), ("2026-01-01", "2026-07-01"), ("2026-07-01", "2027-01-01")): h = X[X.index < a]; parts.append(X.loc[(X.index >= a) & (X.index < z), (h.mean() / h.std()).idxmax()])
        y = pd.concat(parts); e = eq(y, b0.reindex(y.index)); print(f"   chosen each half year, July 2024 on: gain {e.mean()*36500:+.1f} t {tst(e):.1f} against three facts .5 {(q := eq(V[ALL3, .5], b0)['2024-07':]).mean()*36500:+.1f} t {tst(q):.1f}, strict .5 {(q := eq(V['strict', .5], b0)['2024-07':]).mean()*36500:+.1f} t {tst(q):.1f}; picks {[p.name for p in parts]}")
        nl = {}
        for s in (ALL3, "strict"):
            R = place(SC[s]); nl[s] = []
            for _ in range(16): q = R[:, rng.permutation(R.shape[1])]; q = np.where(np.isnan(R), np.nan, np.where(np.isnan(q), .5, q)); nl[s].append(eq(run(q, .5)["2024":], b0).mean() * 36500)
        print("   shuffled scores, gain: " + "; ".join(f"{'three' if s == ALL3 else s} mean {np.mean(v):+.1f} max {max(v):+.1f}" for s, v in nl.items()), flush=True)
        OUT[b] = b0; OUT[b + "|three"] = V[ALL3, .5]; OUT[b + "|strict"] = V["strict", .5]
        pd.DataFrame(OUT).to_parquet(D / f"t1_{b}.parquet")
    log(rows)
