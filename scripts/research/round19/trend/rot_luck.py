"""Frozen yearly picks (chosen on earlier years) on: spot to 21 Dec 2026, perps with funding, Coinbase coins never on Binance spot; random coins; BTC at equal volatility."""
import json, sys
from rot_check import *
YR = M.idx.year
def picks():
    f = HERE / "data/picks.json"
    if not f.exists():
        json.dump({how: {str(y): [int(i) for i in b] for y, b in rolling(D, 2020, k=20, how=how)[1].items()} for how in ("sharpe", "mar")}, open(f, "w"))
    return json.load(open(f))
def wyear(g, y, rnd=None, mode="mom"):
    """weights for year y only; rnd: random persistent score instead of strength. mode 'all' drops the own-momentum filter as well."""
    a = max(int(np.argmax(YR == y)) - 9, 0); b = len(YR) - int(np.argmax(YR[::-1] == y)); s = slice(a, b)
    if g["lb"] not in MOM: MOM[g["lb"]] = mom(LBS[g["lb"]])
    m_ = MOM[g["lb"]].iloc[s]; u = (M.rank.iloc[s] <= g["U"]) & (M.age.iloc[s] >= 30) & m_.notna()
    if mode == "mom": u = u & (m_ > 0)
    if g["gate"] != "none": u = u & M.regime(g["gate"])[0].to_numpy()[s][:, None]
    sc = (m_ / vol.iloc[s] if g["adj"] else m_) if rnd is None else pd.DataFrame(rnd[s], m_.index, m_.columns)
    w = (sc.where(u).rank(axis=1, ascending=False) <= g["K"]).astype(np.float32)
    if g["inv"] == "vt": w = w * (.60 / (vol.iloc[s] * 365**.5)).clip(upper=1).fillna(0)
    return s, (w / g["K"]).rolling(g["H"], min_periods=1).mean().fillna(0).to_numpy(np.float32)
def bookr(pk, rnd=None, mode="mom"):
    W = np.zeros(c.shape, np.float32)
    for y, b in pk.items():
        y = int(y)
        if not (YR == y).any(): continue
        uniq = {}
        for i in b: uniq.setdefault(json.dumps(cfg[i], default=str), []).append(i)
        s, w = None, 0
        for i in b: s, ww = wyear(cfg[i], y, rnd, mode); w = w + ww / len(b)
        on = np.nonzero(YR == y)[0] - 1; on = on[on >= 0]; W[on] = w[on - s.start]
    return W
if __name__ == "__main__":
    pk = picks()
    for how in pk:
        W = bookr(pk[how]); a, to, g = exact(W); x = line(f"{M.kind} {how}20", a); line("  2x costs", exact(W, 2)[0]); print("   Dec 2026:", " ".join(f"{100*v:+.1f}" for v in a["2026-12":]), "sum", round(100 * float((1 + a["2026-12":]).prod() - 1), 1))
        if M.kind == "spot" or M.kind == "spotx": x.rename("ret").rename_axis("date").to_csv(HERE / f"returns_rotation_{how}.csv")
        b = M.btc.pct_change().fillna(0); line(" BTC hold", b); f = x.std() / b["2020":].std(); line(f" BTC hold at {f:.2f}x (same vol)", b * f)
        gt = M.regime("btc100")[0].shift(1, fill_value=False); bg = b * gt; line(" BTC above its 100-day mean", bg); line(" same, at equal vol", bg * (x.std() / bg["2020":].std()))
    if len(sys.argv) > 1:
        n = int(sys.argv[1]); rng = np.random.default_rng(7); real = stat(exact(bookr(pk["sharpe"]))[0]["2020":]); mon = (M.idx.year * 12 + M.idx.month).to_numpy(); mon = mon - mon.min()
        for mode in ("mom", "all"):
            o_ = []
            for j in range(n):
                rnd = rng.random((mon.max() + 1, c.shape[1]))[mon].astype(np.float32); s = stat(exact(bookr(pk["sharpe"], rnd, mode))[0]["2020":]); o_.append((float(s["cagr"]), float(s["sr"])))
            o_ = np.array(o_); print(f"random coins ({mode}) n={n}: cagr mean {o_[:,0].mean():.0f} p95 {np.percentile(o_[:,0],95):.0f} max {o_[:,0].max():.0f}; sharpe mean {o_[:,1].mean():.2f} p95 {np.percentile(o_[:,1],95):.2f} max {o_[:,1].max():.2f}; real {real['cagr']:.0f} / {real['sr']:.2f}", flush=True)
