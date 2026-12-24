"""Short book as really held: each short sold once at 1/n of capital, never resized; its size grows when the stock rises. Pays half-spread + 0.05% a side, the calibrated borrow fee every day on its current size, dividends are inside R. An unexplained last print earns nothing.
A short is bought back at the close after its hold, or when it has doubled (stop), or at gross > cap. Hedge: long IWM for the same size, moved daily at 0.5 bp. Cash earns bills on `cashpay` of equity (default 0)."""
from book22 import *
FE = np.load(UT / "fee3.npy", mmap_mode="r"); _sc = {}
def scol(j):
    if j not in _sc:
        r = np.nan_to_num(np.array(R[:, j], "f8")); r[LAST[j] + 1:] = 0; r[r < -.8] = 0      # payouts missing from the dividend table look like falls: earn nothing
        _sc[j] = (r, np.nan_to_num(np.array(FE[:, j], "f8"), nan=.5))
    return _sc[j]
def short(e, H=63, n=40, cost=1., feex=1., stop=1.0, hedge=1., d0=D0, comm=.0005, cashpay=0., gmax=1.5):
    """e: j, ent, io, hs, sc (lower = worse, first)"""
    J, Ent, Io, Hs, Sc = e.j.values, e.ent.values, e.io.values, e.hs.values, e.sc.values; by = {}
    for i in np.lexsort((Sc, Ent)): by.setdefault((int(Ent[i]), bool(Io[i])), []).append(i)
    pos = {}; eq = 1.; R_, G_ = np.zeros(T), np.zeros(T); tr = []; hv = 0.
    def sell(t, o):
        nonlocal eq
        for i in by.get((t, o), []):
            q = int(J[i])
            if q in pos or len(pos) >= n or t >= LAST[q] or t + 1 >= T or sum(p["v"] for p in pos.values()) > gmax * eq: continue
            u = (Hs[i] + comm) * cost; w = eq / n; g = 1 / float(O[t, q]) if o else 1.; pos[q] = dict(v=w * g, c=w, u=u, x=t + H - 1, t=t, i=i, new=o, f=0.); eq -= w * (g - 1) + w * u
    for t in range(d0, T):
        e0 = eq; eq += hv * IWM[t] + max(eq, 0) * cashpay * TB[t]; sell(t, True); out = []
        for q, p in pos.items():
            r, f = scol(q)
            if not p["new"]: d = p["v"] * r[t]; eq -= d; p["v"] += d
            p["new"] = False; c = p["v"] * f[t] * feex / 252; eq -= c; p["f"] += c
            if t >= p["x"] or t > LAST[q] or p["v"] > (1 + stop) * p["c"]: out.append(q)
        for q in out: p = pos.pop(q); c = p["v"] * (Hs[p["i"]] + comm) * cost if t <= LAST[q] else 0.; eq -= c; tr.append((p["i"], q, p["t"], t, (p["c"] - p["v"] - c - p["f"]) / p["c"] - p["u"], p["f"] / p["c"]))
        sell(t, False); g = sum(p["v"] for p in pos.values()); h = hedge * g; eq -= abs(h - hv) * .00005; hv = h; R_[t] = eq / e0 - 1; G_[t] = g / eq
    return R_, G_, pd.DataFrame(tr, columns=["i", "j", "t0", "t1", "ret", "fee"])
def cand(e, r, c, f1=.3, lo=4e7, hi=1e9, f0=0):
    m = (r < c) & (e.p0.values >= 2) & (e.hs.values < .015) & (e.mc.values >= lo) & (e.mc.values < hi) & (e.fee.values < f1) & (e.fee.values >= f0); u = e[m].copy(); u["sc"] = r[m]; return u
if __name__ == "__main__":
    e = pd.read_parquet(W / "k8_tab.parquet"); z = np.load(W / f"ml_{sys.argv[1]}.npz"); e["hs"] = z["hs"]; e["fee"] = [FE[a, b] for a, b in zip(e.k, e.j)]; r = z["all_mix"]
    for c, H, n, f1 in ((.05, 63, 40, .3), (.05, 42, 40, .3), (.05, 21, 40, .3), (.1, 63, 60, .3), (.1, 42, 60, .3), (.05, 63, 40, .15), (.05, 63, 40, .6), (.1, 63, 60, .05)):
        x, g, t = short(cand(e, r, c, f1), H, n); line(f"short <{c} H{H} n{n} fee<{f1}", x, g); print("     trades", len(t), "win %.2f mean %.3f fee %.3f" % ((t.ret > 0).mean(), t.ret.mean(), t.fee.mean()), flush=True)
    u = cand(e, r, .05); line("  no hedge", *short(u, 63, 40, hedge=0)[:2]); line("  2x costs and fee", *short(u, 63, 40, cost=2, feex=2)[:2]); line("  no stop", *short(u, 63, 40, stop=99)[:2]); line("  stop +50%", *short(u, 63, 40, stop=.5)[:2])
