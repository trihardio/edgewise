"""IDX internals (breadth, flow, stress) and two tradeable baskets, one row a session. Panel: round19/idx52w (before 2020 only stocks still on
Yahoo; from 2020 the exchange files, dead names included). Every column at row t uses data up to the close of t."""
import glob, pathlib, sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
ME = pathlib.Path(__file__).resolve().parent; RES = ME.parents[1]; ROOT = ME.parents[3]; D = ME / "data"


def flow():
    cols = ["date", "code", "close", "value", "volume", "fbuy", "fsell", "listed"]
    a = [pd.read_parquet(f, columns=cols) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=cols)]
    x = pd.concat(a, ignore_index=True); x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x.drop_duplicates(["date", "code"], keep="last")
    x["net"] = (x.fbuy - x.fsell) * x.close; x["fg"] = (x.fbuy + x.fsell) * x.close; x["up"] = 0.
    top = x.groupby("code").value.sum().nlargest(45).index                                   # only for a data check, never a signal
    g = x.groupby("date"); o = pd.DataFrame(dict(fnet=g.net.sum(), fgross=g.fg.sum(), val=g.value.sum(), n=g.size(), fbreadth=x[x.fg > 0].assign(p=lambda d: d.net > 0).groupby("date").p.mean()))
    print("flow rows a year", o.groupby(o.index.year).size().to_dict(), "zero-foreign days", (o.fgross == 0).groupby(o.index.year).sum().to_dict()); return o


if __name__ == "__main__":
    m = pd.read_pickle(RES / "round19/idx52w/data/panel.pkl"); C, O, H, L, R, V, X = (m[k] for k in "COHLRVX"); del m
    idx = C.index; val = (R * V).astype("float32"); tr = C.notna(); Cf = C.ffill(limit=20); v20 = val.fillna(0).rolling(20).mean(); age = tr.cumsum()
    act = (tr.rolling(20).sum() >= 10) & (age >= 60); liq = act & (v20 >= 1e9) & (R.ffill(limit=20) >= 60)
    r = Cf.pct_change(fill_method=None).where(act).clip(-.4, .5); f = {}
    f["n_act"], f["n_liq"] = act.sum(axis=1), liq.sum(axis=1)
    for n in (20, 50, 100, 200):
        a = Cf > Cf.rolling(n, min_periods=int(.9 * n)).mean(); ok = act & Cf.rolling(n, min_periods=int(.9 * n)).mean().notna()
        f[f"br{n}"] = (a & ok).sum(axis=1) / ok.sum(axis=1); f[f"brl{n}"] = (a & ok & liq).sum(axis=1) / (ok & liq).sum(axis=1).clip(lower=1)
    for n in (20, 60, 250):
        hi = (Cf >= Cf.rolling(n, min_periods=int(.9 * n)).max()) & act; lo = (Cf <= Cf.rolling(n, min_periods=int(.9 * n)).min()) & act; same = hi & lo
        f[f"nhnl{n}"] = ((hi & ~same).sum(axis=1) - (lo & ~same).sum(axis=1)) / act.sum(axis=1)
    f["adv"] = ((r > 0).sum(axis=1) - (r < 0).sum(axis=1)) / act.sum(axis=1); up = val.where(r > 0).sum(axis=1); dn = val.where(r < 0).sum(axis=1); f["upval"] = (up - dn) / (up + dn).clip(lower=1)
    f["crash"] = (r < -.05).sum(axis=1) / act.sum(axis=1); f["surge"] = (r > .05).sum(axis=1) / act.sum(axis=1)
    f["val"] = val.sum(axis=1); f["ewl"] = r.where(liq.shift(1, fill_value=False)).mean(axis=1); f["ewa"] = r.mean(axis=1); f["disp"] = r.where(liq).std(axis=1)
    rl = r.where(liq); v1 = rl.rolling(60, min_periods=40).var(); f["corr"] = f["ewl"].rolling(60).var() / v1.mean(axis=1)
    f["med60"] = (Cf / Cf.shift(60) - 1).where(liq).median(axis=1); f["med20"] = (Cf / Cf.shift(20) - 1).where(liq).median(axis=1); f["sk60"] = (Cf / Cf.shift(60) - 1).where(liq).quantile(.9, axis=1) - f["med60"]
    # baskets: chosen at each month's first session from data up to the session before, held as value-capped weights
    v60 = val.fillna(0).rolling(60).median(); px = R.ffill(limit=20); mon = pd.Series(idx.month, idx); first = (mon != mon.shift(1)).to_numpy(); tick = lambda p: np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25)
    cc = (Cf / Cf.shift(1) - 1).to_numpy(float); oc = (C / O - 1).to_numpy(float); vv, pp, aa = v60.to_numpy(float), px.to_numpy(float), act.to_numpy(); n = len(idx); w = None; B = {k: np.zeros(n) for k in ("bk", "bk_oc", "bk_tick", "bk_turn", "bs", "bs_oc", "bs_tick", "bs_turn")}
    for tag, lo_, hi_ in (("bk", 0, 45), ("bs", 45, 145)):
        w = np.zeros(C.shape[1])
        for t in range(260, n):
            if first[t]:
                q = np.where(aa[t - 1] & (pp[t - 1] >= 60), vv[t - 1], 0); q = np.where(q >= 1e9 if tag == "bs" else q > 0, q, 0); o = np.argsort(-q)[lo_:hi_]; o = o[q[o] > 0]; nw = np.zeros_like(w); nw[o] = 1 / max(len(o), 1); B[tag + "_turn"][t] = abs(nw - w).sum(); w = nw
            x = np.nan_to_num(cc[t]); B[tag][t] = w @ x; B[tag + "_oc"][t] = w @ np.nan_to_num(oc[t]); B[tag + "_tick"][t] = w @ np.nan_to_num(tick(pp[t - 1]) / pp[t - 1]); g = w * (1 + x); w = g / g.sum() if g.sum() > 0 else w
    F = pd.DataFrame(f | B, index=idx); F["X"] = X; F = F.join(flow().drop(columns=["val", "n"])); F.astype("float64").to_parquet(D / "internals.parquet")
    a = lambda s: s.groupby(s.index.year).mean().round(2).to_dict(); print("listed active", a(F.n_act)); print("br50", a(F.br50)); print("bk tick %", (F.bk_tick * 100).groupby(idx.year).mean().round(2).to_dict())
    print("bk year %", ((1 + F.bk).groupby(idx.year).prod() * 100 - 100).round(0).to_dict()); print("flat index days", (X.pct_change() == 0).groupby(idx.year).sum().to_dict()); print(F.shape, idx[-1])
