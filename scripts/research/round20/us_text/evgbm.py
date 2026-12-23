"""Walk-forward trees on filing events: which filing, first or repeated, plus price state -> expected 63-session return against matched stocks. -> data/ev_s.parquet (score per company-session)."""
from rulebook import *
import gbm, time
def xy():
    e = pd.read_parquet(W / "lib_e.parquet", columns=["o", "j", "k", "ent", "y", "x21", "x63", "a63", "fee", "mc", "p", "sd60", "m5", "m21", "m126", "m252", "hi52", "dv20", "age"]); e["a"] = np.where(LAST[e.j.values] < e.ent.values + 63, e.x63, e.a63).clip(-1, 3); t = pd.read_parquet(W / "lib_t.parquet"); ty = np.array(sorted(t.ty.unique())); B = np.zeros((len(ty), len(e)), np.uint8); c = np.searchsorted(ty, t.ty.values); B[c, t.o.values] = np.where(t.since > 252, 1, np.where(t.since > 21, 2, 3)); return e, B, ty
STATE = ["mc", "p", "sd60", "m5", "m21", "m126", "m252", "hi52", "to", "fee", "age"]
if __name__ == "__main__":
    e, B, ty = xy(); e["to"] = e.dv20 / e.mc; keep = np.array([not (x.startswith("8-K") and "+" in x and "not" not in x and "3.02+1.01" not in x) for x in ty]); print("types used", keep.sum()); BF = B[keep]; nm = list(ty[keep]); S = e[STATE].values.astype("f4"); y = {"raw": e.a.clip(-.7, .7).values.astype("f4"), "vol": (e.a / (e.sd60 * 8)).clip(-3, 3).values.astype("f4")}; cm = BF.any(0)
    for lab, st, tg in (("f", False, "raw"), ("fs", True, "raw"), ("fsv", True, "vol"), ("s", None, "raw")):
        s = np.full(len(e), np.nan, "f4"); t0 = time.time(); u = 0
        for Y in range(2014, 2027):
            c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); tr = np.flatnonzero((e.k.values + 65 < c) & np.isfinite(y[tg])); te = np.flatnonzero(e.y.values == Y); b, E_ = gbm.bins(S[tr]); q = gbm.bins(S[te], E_)[0]
            if st is None: X1, X2 = b, q
            elif st: X1, X2 = np.vstack([BF[:, tr], b]), np.vstack([BF[:, te], q])
            else: X1, X2 = BF[:, tr], BF[:, te]
            s[te] = 0
            for sd in (1, 2): m = gbm.fit(X1, y[tg][tr], ntree=100, lr=.07, minleaf=300, col=.3, row=.3, seed=sd); s[te] += gbm.predict(X2, m) / 2; u = u + np.bincount(m[2][m[2] >= 0], minlength=X1.shape[0])
        e["s_" + lab] = s; q = e.groupby("y")["s_" + lab].rank(pct=True); names = (nm if st is False else STATE if st is None else nm + STATE); print(lab, round(time.time() - t0), "s used:", " ".join(f"{names[i]}:{u[i]}" for i in np.argsort(-u)[:12]))
        for a, b_ in ((0, .005), (.005, .02), (.02, .05), (.95, .98), (.98, 1)):
            m = (q > a) & (q <= b_); z = e[m]; print(f"  {lab:4s} {a:.3f}-{b_:.3f} n {len(z):5d} fee {100 * z.fee.mean():4.1f}", " ".join("%s: %.2f(%.1f)" % (c_, 100 * (w := tstat(z[c_], z.k))[0], w[1]) for c_ in ("x21", "x63", "a")), "|", " ".join("%s:%.0f" % (str(Y)[2:], 100 * z.x63[z.y == Y].clip(-1, 3).mean()) for Y in range(2014, 2027)), flush=True)
    e[["o", "j", "k", "ent", "y", "fee", "mc", "a", "x63"] + [c for c in e.columns if c.startswith("s_")]].to_parquet(W / "ev_s.parquet")
