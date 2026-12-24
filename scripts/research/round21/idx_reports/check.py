"""Attacks on the Report Vote Book: data cut and rebuilt, dead companies, re-uploads, first-filing dates, parts of the score, wrong companies on the real account."""
import sys
import numpy as np, pandas as pd
import book as B, design3, facts_map
from chain import chain
from design4 import ev, family
from final import votes, acct
from facts_map import prank, FEAT
from model import FUND, PRICE, ridge
L = B.L

if __name__ == "__main__":
    e = ev(); F = pd.read_parquet(B.D / "family4.parquet").astype("float64")
    # 1. cut at 2025-06-30: rebuild ranks and scores from only the reports and prices up to then
    full = pd.read_parquet(B.D / "events.parquet"); cut = pd.Timestamp("2025-06-30"); tc = int(B.IDX.searchsorted(cut, side="right") - 1)
    x = full[full.time <= cut].copy()
    for h in (1, 5, 10, 20, 40, 60, 120): x.loc[x.t + h > tc, [f"x{h}", f"f{h}"]] = np.nan
    x = x[(x.v20 >= 1.5e9) & (x.px >= 60) & (x.late < 200)]; x = prank(x, FEAT); has = x.r_g_np.notna().to_numpy(); wk = x.time.dt.strftime("%G%V"); done = B.IDX.to_numpy()[np.minimum(x.t.to_numpy() + 42, B.T - 1)]
    y = (x.x40.clip(-.5, 1).groupby(wk).rank(pct=True) - .5).to_numpy(); X = x[["r_" + c for c in FUND]].astype(float).fillna(.5).to_numpy() - .5; te = (x.time.dt.year == 2025).to_numpy(); tr = (done < np.datetime64("2025-01-01")) & np.isfinite(y) & has
    p = pd.Series(ridge(X[tr], y[tr], X[te], 100.), index=pd.MultiIndex.from_frame(x[te][["code", "year", "per"]])); o = e.set_index(["code", "year", "per"]).s_fund.reindex(p.index); m = o.notna()
    print("cut at 2025-06-30: scores compared", int(m.sum()), "largest difference", float((p[m] - o[m]).abs().max()))
    # 2. dead companies in the exchange's list
    l = pd.read_parquet(B.D / "list.parquet"); a = l[l.year <= 2021].code.unique(); b = l[l.year >= 2025].code.unique(); C = np.asarray(L.m("C")); cd = {c[4:]: j for j, c in enumerate(L.COLS)}; last = {c: B.IDX[np.where(np.isfinite(C[:, j]))[0][-1]] for c, j in cd.items() if np.isfinite(C[:, j]).any()}
    gone = [c for c in a if c not in b]; dead = [c for c, d in last.items() if pd.Timestamp("2021-06-01") < d < pd.Timestamp("2026-06-01")]
    print("filed by 2021 but not since 2025:", len(gone), "| price series that ended 2021-06 to 2026-06:", len(dead), "of them with reports in the list", sum(c in set(l.code) for c in dead))
    # 3. facts missing for tradable reports
    g = full[(full.v20 >= 1.5e9)]; w = l[l.name.str.lower() == "instance.zip"].drop_duplicates(["code", "year", "per"]); print("reports on file for liquid stocks by year", g.groupby("year").size().to_dict(), "bad downloads", len(open(B.D / "bad.csv").readlines()) if (B.D / "bad.csv").exists() else 0)
    # 4. re-uploads: use only reports whose file is within a day of the first announcement (2023-07 on), then move re-uploads to the announcement day
    n = pd.read_parquet(B.D / "ann_times.parquet"); n["h"] = (n.inst - n.ann).dt.total_seconds() / 3600; q = e.merge(n.rename(columns={"y": "year", "p": "per", "c": "code"})[["code", "year", "per", "h", "ann"]], how="left"); re = (q.h > 24); print("re-uploaded files among scored reports since 2023-07:", round(re[q.time >= "2023-07-01"].mean(), 2), "median delay in days", round(q.h[re].median() / 24, 1))
    pk = chain(F, k=30)[1]; print(B.line("as claimed", acct(votes(e, pk)))); print(B.line("without re-uploaded files", acct(votes(q[~re].reset_index(drop=True), pk))))
    # 5. parts: which facts carry the score
    base = e.copy(); G = {"profit": "g_np sue_a sue_e sue_p sue_s g_ytd g_pbt g_core sue_core accel seq turn".split(), "sales and margin": "g_sales d_gm d_om om gm".split(), "cash": "acc d_cfo cfo_a g_cfo g_rec d_cash".split(), "level and price": "roe ttm_p q4_p bm".split(), "balance": "lev d_lev d_ar d_inv".split()}
    lab = (base.x40.clip(-.5, 1).groupby(base.time.dt.strftime("%G%V")).rank(pct=True) - .5).to_numpy(); hs = base.r_g_np.notna().to_numpy(); dn = B.IDX.to_numpy()[np.minimum(base.t.to_numpy() + 42, B.T - 1)]
    def refit(cols):
        X = base[["r_" + c for c in cols]].astype(float).fillna(.5).to_numpy() - .5; p = np.full(len(base), np.nan)
        for Y in range(2021, 2027): tr = (dn < np.datetime64(f"{Y}-01-01")) & np.isfinite(lab) & hs; te = (base.time.dt.year == Y).to_numpy(); p[te] = ridge(X[tr], lab[tr], X[te], 100.)
        z = base.drop(columns=[c for c in base if c in ("s_z", "r_s_z")]).assign(s_z=np.where(hs, p, np.nan)); z = prank(z, ["s_z"]); r = [B.book(z, z.r_s_z.to_numpy(), z.r_s_z.to_numpy() >= .8, K=25, hold=250, trail=.25, nextrep=True, trend=t, fresh=10, start="2023-01-01") for t in ("none", "hi")]; ic = z.s_z.corr(z.x40, method="spearman"); return sum(r) / 2, ic
    for n_, c in [("all report facts", FUND)] + [(k + " only", v) for k, v in G.items()] + [("without " + k, [c for c in FUND if c not in v]) for k, v in G.items()] + [("price facts only", PRICE)]: r, ic = refit(c); print(B.line(f"  {n_} (ic {ic:.3f})", r))
    X = base[["r_" + c for c in FUND]].astype(float).fillna(.5).to_numpy() - .5; tr = np.isfinite(lab) & hs; Z = X[tr] - X[tr].mean(0); w_ = np.linalg.solve(Z.T @ Z + 100 * np.eye(Z.shape[1]), Z.T @ (lab[tr] - lab[tr].mean())); print("weights for 2027:", {c: round(v, 3) for c, v in sorted(zip(FUND, w_), key=lambda a: -abs(a[1]))[:12]})
    # 6. wrong companies on the real account, choice included
    out = []
    for s in range(20):
        g_ = np.random.default_rng(500 + s); z = e.copy(); k = z.time.dt.strftime("%G%V")
        for c in ("r_s_fund", "r_s_all", "r_s_ens"): z[c] = z.groupby(k)[c].transform(lambda v: g_.permutation(v.to_numpy()))
        out.append(L.st(acct(votes(z, pk))))
    d = pd.DataFrame(out); print("wrong companies, same account, 20 draws: a year mean", round(d.cagr.mean(), 1), "best", d.cagr.max(), "Sharpe mean", round(d.sh.mean(), 2), "best", d.sh.max())
