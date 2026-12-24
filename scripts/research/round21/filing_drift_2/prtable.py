"""Realistic release entry. (1) the parsed release rows go into round 20's own fact builder as if they were the first filing of the period; (2) data/ev_pr.npz = the `qo` table, but where a release text was read and
gives net income, the filing is bought at the first auction after the release on the facts of the release only (what it does not say is missing). Releases without a text on disk wait for the report."""
import os, subprocess
from early import *
P = DD / "pr"; FILL = "nofill" not in sys.argv
def facts():
    (P / "wide").mkdir(parents=True, exist_ok=True); W = UF / "data/wide"
    for f in [*W.glob("*.parquet")]:
        if not (P / "wide" / f.name).exists(): os.symlink(f, P / "wide" / f.name)
    if not (P / "base.npz").exists(): os.symlink(UF / "data/base.npz", P / "base.npz")
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2; set TimeZone='America/New_York'"); one = str(sorted(W.glob("2024*.parquet"))[0]); cols = [r[0] for r in c.execute(f"describe select * from read_parquet('{one}')").fetchall()]; d = pd.read_parquet(DD / "pr_rows.parquet"); d = d[d.groupby("accession_number").net_income.transform(lambda x: x.notna().any())]
    d["accession_number"] = "!" + d.accession_number; d["currency"] = "USD"; d["accepted_at"] = pd.to_datetime(d.accepted_at) - pd.Timedelta(days=1); d["filed_date"] = d.accepted_at.dt.date      # a day early in this table only, so that a report of the same day never fills a gap of the release; the trading date comes from ev_po
    d = d[[k for k in d.columns if k in cols]]; c.register("d", d); sel = ",".join(f"d.{k}" if k not in ("accepted_at",) else "d.accepted_at::timestamptz accepted_at" for k in d.columns)
    c.execute(f"copy (select * from (select * from read_parquet('{one}') limit 0) union all by name select {sel} from d) to '{P}/wide/pr.parquet' (format parquet)"); print("release rows", len(d), d.accession_number.nunique(), "releases")
    subprocess.run([sys.executable, str(UF / "facts.py")], env={**os.environ, "USF_D": str(P)}, check=True, stdout=subprocess.DEVNULL)
def table():
    po, qo = np.load(DD / "ev_po.npz"), np.load(DD / "ev_qo.npz"); f = np.load(P / "ev.npz"); f0 = np.load(UF / "data/ev.npz"); nm = [str(x) for x in po["names"]]; j, a0 = po["j"].astype("i8"), po["a0"].astype("i8")
    k0 = pd.DataFrame({"j": f0["j"], "a0": f0["a"].astype(int), "k": f0["k"]}).drop_duplicates(["j", "a0"], keep="last"); r = pd.DataFrame({"j": j, "a0": a0}).merge(k0, on=["j", "a0"], how="left"); q = pd.DataFrame({"j": f["j"], "k": f["k"], "x": np.arange(len(f["j"]))}); x = r.merge(q, on=["j", "k"], how="left").x.values
    d = pd.read_parquet(DD / "pr_rows.parquet"); has = set(d.i[d.net_income.notna()]); e = po["e"] & np.isin(np.arange(len(j)), list(has)) & np.isfinite(x); xi = np.nan_to_num(x).astype(int); X = np.where(e[:, None], po["X"], qo["X"]); ix = {n: c for c, n in enumerate(nm)}; m = po["mc"]; rn = lambda k: f[k][xi].astype("f8")
    ev = np.maximum(m + np.nan_to_num(rn("rDEBT")) - np.nan_to_num(rn("rCASH")), .1 * m); V = {"v_" + k: rn(n) / m for k, n in dict(ep="rNI", cfp="rCFO", sp="rREV", fcfp="rFCF", bp="rEQ", repp="rREP", divp="rDIV", issp="rISS", rdp="rRD", sbcp="rSBC", cashp="rCASH", ncav="rNCA", dep="rqdNI", debtp="rDEBT").items()}
    V |= {"v_gpev": rn("rGP") / ev, "v_oiev": rn("rOI") / ev, "v_nrep": (rn("rREP") - rn("rISS")) / m}
    for n in nm:
        if n.startswith("f_") and n not in ("f_late", "f_dlate"): V[n] = rn(n[2:])
    # what the release leaves out: the figure of the company's last report, known then; ratios to the market value are put on today's value
    s = np.lexsort((a0, j)); pv = np.full(len(j), -1); ok = np.r_[False, (j[s][1:] == j[s][:-1]) & (a0[s][1:] - a0[s][:-1] <= 130)]; pv[s[ok]] = s[np.flatnonzero(ok) - 1]; base_ = np.load(DD / "ev_base.npz"); Xb, mb = base_["X"], base_["mc"]
    for n in V:
        old = np.where(pv >= 0, Xb[pv, ix[n]] * (mb[pv] / m if n.startswith("v_") else 1), np.nan); V[n] = np.where(np.isfinite(V[n]), V[n], old) if FILL else V[n]
    o = []
    for n, v in V.items():
        c = ix[n]; was = po["X"][e, c]; X[e, c] = v[e]; now = X[e, c]; h, g = np.isfinite(was), np.isfinite(now); b = h & g; o.append((n, h.mean(), (g & h).sum() / max(h.sum(), 1), pd.Series(was[b]).corr(pd.Series(now[b]), method="spearman") if b.sum() > 50 else np.nan))
    o = pd.DataFrame(o, columns=["fact", "report has", "release has too", "rank corr"]); o.to_csv(DD / "pr_facts.csv", index=False); print(o.set_index("fact").loc[["f_roa", "f_qdni", "f_sue", "f_sur", "f_qsg", "f_dgm", "v_ep", "v_sp", "v_bp", "f_cfoa", "f_ag", "f_om"]].round(2).T.to_string())
    out = {k: np.where(e.reshape((-1,) + (1,) * (po[k].ndim - 1)), po[k], qo[k]) if po[k].ndim and len(po[k]) == len(j) and k not in ("X", "names") else po[k] for k in po.files}; out |= dict(X=X.astype("f4"), e=e); np.savez(DD / "ev_pr.tmp.npz", **out); (DD / "ev_pr.tmp.npz").rename(DD / "ev_pr.npz")
    b = (m >= 5e7) & (m < 3e8) & (yr[po["a"]] >= 2016); print("band filings", b.sum(), "release came first", po["e"][b].mean().round(3), "of these read from the text", (e & b).sum() / (po["e"] & b).sum(), {int(y): round(float(e[b & (yr[po['a']] == y)].sum() / po["e"][b & (yr[po["a"]] == y)].sum()), 2) for y in range(2016, 2027)})
if __name__ == "__main__":
    if "table" not in sys.argv: facts()
    table(); score("pr", "full")
