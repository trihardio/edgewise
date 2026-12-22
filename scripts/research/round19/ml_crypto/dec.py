"""One read of December 1-21, 2026 for the frozen book: same facts, same menu, weights last refit on 1 October 2026."""
from sdf import *
import feats
from core import band, vol_target
from menu import HS, LAM, LIN, SL, slice_, wide_cols
sys.path.insert(0, str(ME.parents[1] / "round18/sleeves")); import facts as X  # noqa: E402
rd = lambda k: pd.read_parquet(ME / f"data/dec_{k}.parquet")  # noqa: E731
wide_ = lambda s: s.unstack(0).rename(columns=lambda c: "binance:" + c)  # noqa: E731
DAYS = pd.date_range("2026-12-01", "2026-12-21", tz="UTC")


class PX(Panel):
    def __init__(self):
        super().__init__(); h = rd("h"); h.index.names = ["sym", "t"]; self.h1 = h.assign(day=h.index.get_level_values(1).floor("D"), hr=h.index.get_level_values(1).hour)
        g = self.h1.groupby([h.index.get_level_values(0), "day"]); ix = self.idx.append(DAYS)
        N = {"o": g.open.first(), "h": g.high.max(), "l": g.low.min(), "c": g.close.last(), "qv": g.qv.sum()}; N["taker"] = g.tb.sum() / N["qv"]
        ex = lambda a, s: pd.concat([a, wide_(s).reindex(index=DAYS, columns=self.cols)]).reindex(ix)  # noqa: E731
        for k, s in N.items(): setattr(self, k, ex(getattr(self, k), s))
        f = rd("f").f.reset_index(); f.columns = ["sym", "t", "f"]
        self.fund = ex(self.fund, f.groupby(["sym", f.t.dt.floor("D")]).f.sum()); fp = f.groupby(["sym", (f.t - pd.Timedelta(minutes=1)).dt.floor("D")]).f.sum(); self.fp = ex(self.fp, fp).fillna(0)
        self.idx = ix; self.ret = (self.o.shift(-1) / self.o - 1).fillna(self.c / self.o - 1); self.net = self.ret.fillna(0) - self.fp
        self.med = self.qv.rolling(30, min_periods=15).median(); self.age = self.c.notna().cumsum().where(self.c.notna())
        self.vol = self.c.pct_change(fill_method=None).rolling(30, min_periods=20).std(); self.rank = self.med.rank(axis=1, ascending=False)
        h = self.h1; last = self.c0 = pd.read_parquet(R17 / "close.parquet").iloc[-1]; sy = h.index.get_level_values(0)
        r = np.log(h.close).groupby(level=0).diff(); first = ~sy.duplicated(); r[first] = np.log(h.close[first].to_numpy() / last["binance:" + sy[first]].to_numpy()); r = r.clip(-.5, .5)
        sf, dn, tk = 2 * h.tb - h.qv, r < 0, h.tb / h.qv
        V = {"sf": sf, "qv": h.qv, "sf_dn": sf.where(dn), "qv_dn": h.qv.where(dn), "sf_up": sf.where(~dn), "qv_up": h.qv.where(~dn), "nbuy": (tk > .5).astype(float), "r2": r**2, "r3": r**3, "r2dn": (r**2).where(dn),
             "absr": r.abs(), "rsf": r * sf / 1e6, "sf2": (sf / 1e6) ** 2, "sf_us": sf.where(h.hr >= 16), "qv_us": h.qv.where(h.hr >= 16), "sf_asia": sf.where(h.hr < 8), "qv_asia": h.qv.where(h.hr < 8), "s_asia": r.where(h.hr < 8), "s_us": r.where(h.hr >= 16)}
        self.N = {k: wide_(s.groupby([sy, h.day]).sum()) for k, s in V.items()}; p = rd("p").p; self.N["prem"] = wide_(p.groupby([p.index.get_level_values(0), p.index.get_level_values(1).floor("D")]).mean())

    def fact(self, k):
        a = pd.read_parquet(ME.parents[1] / f"round18/sleeves/cache/facts_full/{k}.parquet")
        return (pd.concat([a[a.index < DAYS[0]], self.N[k]]) if k in self.N else a).reindex(index=self.idx, columns=self.cols).astype(float)


old = X.spot; ds = rd("s")
X.spot = lambda mode, idx, cols: {k: pd.concat([v[v.index < DAYS[0]], wide_(ds[k])]).reindex(index=idx, columns=cols) for k, v in old(mode, idx, cols).items()}
if __name__ == "__main__":
    P = PX(); u = P.uni(300, 1e6) & P.taker.rolling(7, min_periods=5).mean().notna() & P.vol.notna(); ii, jj = np.where(u.to_numpy()); F = feats.facts(P)
    D = {"d": ii.astype(np.int16), "s": jj.astype(np.int16)}; W0 = pd.read_parquet(ME / "data/wide.parquet"); cols = wide_cols(W0)
    for k in cols: D[k] = (F.pop(k).replace([np.inf, -np.inf], np.nan).where(u).rank(axis=1, pct=True) - .5).to_numpy(np.float32)[ii, jj]
    del F; D["rank"], D["vol"] = P.rank.to_numpy(np.float32)[ii, jj], P.vol.to_numpy(np.float32)[ii, jj]; W = pd.DataFrame(D)
    n0 = len(W0); print("rows before December", (W.d < len(P.idx) - 21).sum(), "saved", n0); W["y1"] = 0.
    for c in ("ret7", "tk7", "nbuy7", "corr" if "corr" in cols else "flowcorr14", "sp7", "pr7", "flow_us7"): print(c, "missing in December", round(W[W.d >= len(P.idx) - 21][c].isna().mean() * 100, 1), "| gap to saved", float(np.nanmax(np.abs(W[c].to_numpy()[:n0] - W0[c].to_numpy()))) if (W.d < len(P.idx) - 21).sum() == n0 else "-")
    del W0; T, k = 0, 0
    for lo, hi in SL:
        L = slice_(W, lo, hi, cols)
        for H in HS:
            C = chain(Rff(P, L, cols, H, 0, top=9999), LIN, cols, start="2026-07-01")[0]; C |= Rff(P, L, cols, H, 3000, seed=7, top=9999).fit(LAM, start="2026-07-01")
            T = T + sum(C.values()); k += len(C)
        print(lo, hi, flush=True)
    T = T / k; old_T = pd.read_parquet(ME / "data/T_all.parquet").astype(float); print("cells", k, "gap to saved targets 2026-11-20", float((T.loc["2026-11-20"] - old_T.loc["2026-11-20"]).abs().max()))
    T.astype(np.float32).to_parquet(ME / "data/T_dec.parquet"); g = old_T.abs().sum(axis=1)["2022":].mean()
    B = band(P, vol_target(P, T, .15), .0015); held = B.loc["2026-12-01":].abs().max(); print("held without December bars", [k for k in held[held > 1e-4].index if np.isnan(P.c.loc["2026-12-21", k])])
    for nm, x in (("15% target", pnl(P, B)), ("gross 1", pnl(P, T / g)), ("gross 1, before costs", pnl(P, T / g, 0))):
        x = x["2026-12-01":]; print(f"{nm}: Dec 1-21 {((1 + x).prod() - 1) * 100:+.2f}% worst day {x.min() * 100:.2f}% days up {(x > 0).sum()}/{len(x)}")
    x = P.net.where(P.uni(150)).mean(axis=1)["2026-12-01":]; print("market", round(((1 + x).prod() - 1) * 100, 1))
