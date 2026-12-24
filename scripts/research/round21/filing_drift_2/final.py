"""Rolling proof of one table: 54 books (3 size bands x cut 0.97, 0.98, 0.99 x 10, 21, 42 sessions x 10, 20 names) as in round 20; each January the best five by Sharpe on the years before trade the next year.
final.py grid <v> [tag key=value ...]  -> data/grid_<v>_<tag>.npz and the chained numbers; keys: cost, oc (half-spreads paid at the open), dv (traded $ a day at least), px, delay"""
from books import *
BANDS = {"50-300m": (5e7, 3e8), "300m-2b": (3e8, 2e9), "50m-2b": (5e7, 2e9)}; d0 = int(np.searchsorted(yr, 2016)); d14 = int(np.searchsorted(yr, 2014))
def grid(e, g, extra=None, **kw):
    G, nm_, TR = [], [], []
    for bn, (lo, hi) in BANDS.items():
        for th in (.97, .98, .99):
            k = picks(e, g, th, lo, hi); k = k if extra is None else k[extra[k]]
            for H in (10, 21, 42):
                for n in (10, 20): r, inv, tr = book(e, k, g, H, n, **kw); G.append(np.stack([r, inv])); nm_.append(f"{bn} >{th} H{H} n{n}"); TR.append(tr)
    return np.array(G), nm_, TR
def roll(G, top=5, y0=2016):
    """-> daily returns, invested share, chosen versions by year"""
    r, inv, ch = np.zeros(T), np.zeros(T), {}
    for y in range(y0, 2027):
        a, b = np.searchsorted(yr, y), np.searchsorted(yr, y + 1); h = G[:, 0, d14:a]; s = h.mean(1) / (h.std(1) + 1e-9); k = np.argsort(-s)[:top]; r[a:b] = G[k, 0, a:b].mean(0); inv[a:b] = G[k, 1, a:b].mean(0); ch[y] = k
    return r, inv, ch
def line(tag, r, inv=None):
    s = B.st(r, d0); x = np.array(list(s["yr"].values())); nb = (np.prod(1 + np.delete(x, x.argmax()) / 100) ** (1 / (len(x) - 1)) - 1) * 100
    print(f"{tag:42s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f} w/o best {nb:.0f}%" + (f" in {inv[d0:].mean() * 100:.0f}%" if inv is not None else "") + " | " + " ".join(map(str, s["yr"].values())), flush=True); return s
if __name__ == "__main__":
    v = sys.argv[2]; tag = sys.argv[3] if len(sys.argv) > 3 else "1x"; kw = {k: float(x) for k, x in (q.split("=") for q in sys.argv[4:])}; e, g = load(v, "full3" if kw.pop("seeds3", 0) else "full"); ex = None
    if "dv" in kw: ex = np.load(UF / "data/evt2.npz")["dv"] >= kw.pop("dv")
    if "px" in kw: ex = e["px"] >= kw.pop("px")
    if "late" in kw: e["a"] = e["a"].astype(int) + int(kw.pop("late")); e["opn"] = np.zeros(len(g), bool)          # sessions late, at the close
    if "noopen" in kw: e["opn"] = np.zeros(len(g), bool); kw.pop("noopen")
    if "atopen" in kw: O_ = np.array([arr("O")[min(x + 1, T - 1), q] for x, q in zip(e["a"].astype(int), e["j"])], "f8"); e["opn"] = np.isfinite(O_) & (O_ > .5) & (O_ < 2) & (SRC[e["j"]] == 1); e["g0"] = np.where(e["opn"], 1 / O_, 1.); kw.pop("atopen")          # same picks and evening, next open instead of next close
    G, nm_, TR = grid(e, g, ex, **kw); r, inv, ch = roll(G); s = line(f"{v} {tag} chain top5", r, inv)
    if tag in ("1x", "3seeds"):
        line(f"{v} chain best one", *roll(G, 1)[:2]); al = [B.st(x[0], d0) for x in G]; print("versions that made money", sum(q["cagr"] > 0 for q in al), "of", len(al), "median", round(np.median([q["cagr"] for q in al]), 1)); print({y: [nm_[q] for q in ch[y]] for y in (2016, 2020, 2026)})
        tr = TR[nm_.index("50-300m >0.98 H21 n20")]; tr = [t for t in tr if t[1] >= d0]; x = np.array([t[3] for t in tr]); print("simple form trades", len(x), "win", (x > 0).mean().round(3), "mean", x.mean().round(4), "median", np.median(x).round(4), "days with a buy", len({t[1] for t in tr})); o = 1 / e["g0"][[t[0] for t in tr]]; q = e["opn"][[t[0] for t in tr]]; m = 1 / o[q] - 1
        print("open to close on the buying day: at an open", q.sum(), "mean", m.mean().round(4), "median", np.median(m).round(4), "without the 5% at each end", np.sort(m)[len(m) // 20: -len(m) // 20].mean().round(4), "largest", np.sort(m)[-5:].round(2)); np.savez(DD / f"trades_{v}.npz", tr=np.array(tr))
    np.savez(DD / f"grid_{v}_{tag}.npz", G=G.astype("f4"), names=np.array(nm_), r=r, inv=inv)
