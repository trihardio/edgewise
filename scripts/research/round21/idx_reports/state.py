"""Fifth family: every fifth session rank all liquid stocks on their latest report (numbers as first filed) at today's price; ridge refitted each January on earlier
weeks; hold the best K, sell what leaves the best keep x K. Prints the rolling chain, the control (reports dealt to other companies) and writes family5.parquet."""
import sys, itertools
import numpy as np, pandas as pd
import book as B
from model import ridge
from chain import chain
L = B.L; T, N = B.T, B.N
RAW = "g_np sue_a g_ytd g_sales g_core sue_core accel d_gm d_om om acc d_cfo cfo_a turn roe lev d_lev aud".split()
PX = "hi rsm m252 vol60 r5".split()


def panel(off=0):
    e = pd.read_parquet(B.D / "events.parquet"); e = e[e.late < 200].sort_values(["t", "time"]); i0 = B.IDX.searchsorted(pd.Timestamp("2019-08-01")); days = np.arange(i0 + off, T - 1, 5); v, R = L.m("v20"), np.load(B.D / "quoted.npy", mmap_mode="r"); C, O = L.m("C"), L.m("O"); ew = np.load(B.D / "ew.npy")
    e = e.assign(ni4=4 * e.q_np * e.fxr, nittm=e.ttm * e.fxr, dn=e.d_np * e.fxr, bk=e.eqty * e.fxr); cols = RAW + ["ni4", "nittm", "dn", "bk", "shares"]; V = {}; last = np.full((N, len(cols)), np.nan); lt = np.full(N, -999); A = e[cols].to_numpy(float); et, ej = e.t.to_numpy(), e.j.to_numpy(); k = 0; out = []
    for t in days:
        while k < len(e) and et[k] <= t: last[ej[k]] = A[k]; lt[ej[k]] = et[k]; k += 1
        ok = (np.nan_to_num(v[t]) >= 1.5e9) & (np.nan_to_num(R[t]) >= 60) & (t - lt <= 110); j = np.where(ok)[0]
        if len(j) < 60: continue
        d = pd.DataFrame(last[j], columns=cols); mc = (d.shares * R[t, j]).where(lambda x: x > 0)
        for c in ("ni4", "nittm", "dn", "bk"): d["p_" + c] = d[c] / mc
        for c in PX: d[c] = np.asarray(L.m(c)[t, j], float)
        d["age"] = t - lt[j]; F = RAW + ["p_ni4", "p_nittm", "p_dn", "p_bk", "age"] + PX; r = (d[F].rank(pct=True) - .5).where(d[F].notna(), 0.); a = min(t + 41, T - 1)
        r["y"] = np.where(t + 41 < T, C[a, j] / O[t + 1, j] - ew[a] / ew[t], np.nan); r["y"] = r.y.rank(pct=True) - .5; r["t"] = t; r["j"] = j; r["has"] = d.g_np.notna().to_numpy(); out.append(r.astype("float32"))
    p = pd.concat(out, ignore_index=True); return p


def score(p, F):
    s = np.full(len(p), np.nan); t = p.t.to_numpy().astype(int); X = p[F].to_numpy(float); y = p.y.to_numpy(float); Y = B.IDX.year.to_numpy()
    for yr in range(2021, 2027): st = B.IDX.searchsorted(pd.Timestamp(f"{yr}-01-01")); tr = (t + 42 < st) & np.isfinite(y); te = Y[t] == yr; s[te] = ridge(X[tr], y[tr], X[te], 1000.)
    return s


def family(p, S, rng=None):
    out = {}; t, j = p.t.to_numpy().astype(int), p.j.to_numpy().astype(int); br = np.asarray(L.m("br"))
    for n, s in S.items():
        g = pd.Series(s).groupby(t); rk = g.rank(ascending=False, method="first") if rng is None else pd.Series(rng.random(len(s))).groupby(t).rank(method="first"); M = np.full((T, N), np.nan, "float32"); M[t, j] = rk; day = np.zeros(T, bool); day[np.unique(t[np.isfinite(s)])] = True
        for K, keep, gt, hi in itertools.product((10, 20, 30), (2, 4), (0., .3), (False, True)):
            with np.errstate(invalid="ignore"):
                sc = np.where((M <= K) & (br > gt)[:, None], -M, np.nan).astype("float32"); ex = (~(M <= keep * K) & day[:, None]).astype("uint8")
                if hi: sc[~(np.asarray(L.m("hi")) >= .8)] = np.nan
            out[f"{n}|{K}|keep{keep}|br{gt}|{'hi' if hi else 'none'}"] = L.run([L.sleeve(sc, ex, K)], start="2021-01-04").astype("float32")
    return pd.DataFrame(out).astype("float64")


if __name__ == "__main__":
    p = panel(); print(len(p), "rows", p.t.nunique(), "weeks, names a week", round(len(p) / p.t.nunique())); rep = RAW + ["p_ni4", "p_nittm", "p_dn", "p_bk", "age"]
    S = {"report": score(p, rep), "report+price": score(p, rep + PX), "price": score(p, PX), "plain": p[["p_ni4", "roe", "p_bk", "g_core", "cfo_a"]].mean(axis=1).where(B.IDX.year.to_numpy()[p.t.to_numpy().astype(int)] >= 2021).to_numpy()}
    yy = B.IDX.year.to_numpy()[p.t.to_numpy().astype(int)]
    for n, s in S.items(): print(n, "rank correlation with next 40 sessions", {y: round(pd.Series(s[yy == y]).corr(pd.Series(p.y.to_numpy()[yy == y]), method="spearman"), 3) for y in range(2021, 2027)}); p["s_" + n] = s
    p.to_parquet(B.D / "state.parquet"); F = family(p, S); F.astype("float32").to_parquet(B.D / "family5.parquet"); a = F["2023":]
    for n in S:
        c = [x for x in F if x.split("|")[0] == n]
        for k in (1, 8): r, pk = chain(F[c], k=k); print(B.line(f"{n}, top {k}", r))
        print(B.line(f"{n}, average rule", a[c].mean(axis=1)))
    c = [x for x in F if not x.startswith("price")]; r, pk = chain(F[c], k=10); print(B.line("report scores, top 10", r)); print({y: v[0] for y, v in pk.items()})
    G = pd.concat([family(p, {"report": S["report"]}, np.random.default_rng(s)).add_suffix(f"#{s}") for s in range(4)], axis=1); print(B.line("random names, average rule", G["2023":].mean(axis=1)))
    d = pd.DataFrame([(*x.split("|"), L.cagr(a[x]), L.st(a[x])["sh"]) for x in F], columns="score K keep gate hi cagr sh".split()); print(d.pivot_table(index="score", columns=["K", "keep"], values="cagr").round(1)); print(d.pivot_table(index="score", columns=["gate", "hi"], values="sh").round(2))
