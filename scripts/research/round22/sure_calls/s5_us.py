"""Statement 5: small US companies that should not be held. 'Will do worse than the Russell 2000 fund (IWM) over h sessions', 'will be lower', and 'will be higher'.
Survivor-free panel 2010 to 21 December 2026 (rounds 19, 20, 22). An unexplained last print costs an owner half (takeovers repaired by lab nasdaq_small); the avoid call books
nothing at such an end, so the hit rate is not helped by it. Facts: price, size, trading, and the warning filings of the last 63 and 252 sessions, known the evening before.

One job each, because all of it in one job took 2.9 GB and blocked the queue: `s5_us.py build`, then `s5_us.py 63`, `126`, `252` (add `worse`, `lower` or `higher` for one call only)."""
import json

from core import *

HZ = (63, 126, 252)
HERE = Path(__file__).resolve().parent / "data"


def build():
    sys.path.insert(0, str(RS / "round22/nasdaq_small"))
    sys.path.insert(0, str(RS / "round20/us_text"))
    import lib22 as L

    T, N, CI = L.T, L.N, L.CI
    ev = np.arange(260, T - 1, 10)                          # evenings
    fl = pd.read_parquet(L.W / "flags.parquet")
    vc = fl.t.value_counts()
    kinds = [k for k in vc.index if vc[k] >= 1500][:60]
    by = {j: g for j, g in fl[fl.t.isin(kinds)].groupby("j")}
    kid = {k: i for i, k in enumerate(kinds)}
    n, Z = 0, []
    with open(HERE / "s5_X.tmp", "wb") as out:
        for a in range(0, N, 100):
            b = min(N, a + 100)
            mc = pd.DataFrame(np.array(L.MC[:, a:b])).ffill(limit=5).to_numpy()
            px = pd.DataFrame(np.array(L.P[:, a:b])).ffill(limit=5).to_numpy()
            dv, cs, cl = (np.array(x[:, a:b]) for x in (L.DV20, L.CS, L.CL))
            sq = np.vstack([np.zeros((1, b - a)), np.cumsum(np.minimum(np.diff(cs, axis=0), 1.) ** 2, 0)])
            for i in range(b - a):
                j = a + i
                e = ev[ev < L.LAST[j] - 1]
                m = mc[e, i]
                e = e[(m >= 1.5e7) & (m < 2e9) & (px[e, i] >= .2) & np.isfinite(px[e, i])]
                if not len(e):
                    continue
                f0 = np.column_stack([cs[e + 1, i] - cs[e + 1 - k, i] for k in (5, 20, 60, 120, 250)] + [np.sqrt((sq[e + 1, i] - sq[e + 1 - k, i]) / k) for k in (20, 60, 250)]
                                     + [np.log10(mc[e, i]), np.log10(px[e, i]), np.log10(np.maximum(dv[e, i], 1)), np.log10(np.maximum(dv[e, i], 1)) - np.log10(mc[e, i])]).astype("f4")
                f1 = np.zeros((len(e), 2 * len(kinds)), "f4")
                if j in by:
                    for k_, q in by[j].groupby("t"):
                        s = np.sort(q.k.to_numpy())
                        c = np.searchsorted(s, e, side="right")
                        f1[:, kid[k_]] = c - np.searchsorted(s, e - 63, side="right")
                        f1[:, len(kinds) + kid[k_]] = c - np.searchsorted(s, e - 252, side="right")
                o = [np.full(len(e), j), e]
                for h in HZ:                                 # in at the close after the evening, out h sessions later
                    x = np.minimum(e + 2 + h, T)
                    full = e + 2 + h <= T
                    o += [np.where(full, cs[x, i] - cs[e + 2, i], np.nan), np.where(full, cl[x, i] - cl[e + 2, i], np.nan), np.expm1(CI[x] - CI[e + 2])]
                np.column_stack([f0, f1, CI[e + 1] - CI[e - 59], CI[e + 1] - CI[e - 199]]).astype("f4").tofile(out)
                Z.append(np.column_stack(o))
                n += len(e)
    np.save(HERE / "s5_Z.npy", np.vstack(Z))
    np.save(HERE / "s5_days.npy", L.days)
    (HERE / "s5_X.tmp").rename(HERE / "s5_X.f4")
    names = ["r5", "r20", "r60", "r120", "r250", "v20", "v60", "v250", "mc", "px", "dv", "turn"] + [f"{k}|63" for k in kinds] + [f"{k}|252" for k in kinds] + ["iwm60", "iwm200"]
    (HERE / "s5_names.json").write_text(json.dumps(names), encoding="utf-8")
    print("rows", n, "facts", len(names), "companies", len(Z))


def fit(h, only, last=2026):
    names = json.loads((HERE / "s5_names.json").read_text(encoding="utf-8"))
    X = np.memmap(HERE / "s5_X.f4", "f4", "r").reshape(-1, len(names))
    Z = np.load(HERE / "s5_Z.npy", mmap_mode="r")
    days = pd.DatetimeIndex(np.load(HERE / "s5_days.npy"))
    q = 2 + 3 * HZ.index(h)
    e, j, s, l, im = np.array(Z[:, 1], int), np.array(Z[:, 0], int), *(np.array(Z[:, q + i], "f8") for i in range(3))
    ok = np.isfinite(s)
    t, end = days[e], days[np.minimum(e + 2 + h, len(days) - 1)]
    gs, gl, dv = np.expm1(s), np.expm1(l), np.array(X[:, 10])
    cost = 2 * (np.clip(.06 - .02 * (dv - 4), .002, .06) + .0005)          # half-spread by dollar volume: 6% at $10,000 a day, 0.2% from $8m
    R = []
    for nm, y, net in ((f"worse than IWM, {h}", gs < im, im - gs), (f"lower, {h}", gs < 0, im - gs), (f"higher, {h}", gl - cost > 0, gl - cost)):
        if only and not nm.startswith(only):
            continue
        p, imp = walk(X, y.astype(int), t, end, 2013, seeds=1, trees=200, min_leaf=1000, fit=ok, last=last)
        z = pd.DataFrame(dict(t=t, end=end, p=p, hit=y.astype(float), net=np.clip(net, -10, 10), j=j, block=e // h, mc=np.array(X[:, 8]), stock=gs))[ok].dropna(subset=["p"])
        if last < 2026:                                                    # a shortened run only measures memory
            continue
        z.to_parquet(HERE / f"s5_{nm.split(',')[0].replace(' ', '_')}_{h}.parquet")
        R += curve(z, 2015, name=nm)[0]
        print(nm, pd.Series(imp, names).sort_values(ascending=False).index[:12].tolist(), flush=True)
    table(R)


if __name__ == "__main__":
    build() if sys.argv[1] == "build" else fit(int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "", int(sys.argv[3]) if len(sys.argv) > 3 else 2026)
