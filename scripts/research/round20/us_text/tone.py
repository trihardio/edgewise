"""Loughran-McDonald word counts of every 10-K and 10-Q against the company's own report a year earlier. -> data/tone.parquet (per report), data/ftone.npz (on the grid), decile test on stdout."""
from grid import *
WC = ["N_Negative", "N_Positive", "N_Uncertainty", "N_Litigious", "N_StrongModal", "N_WeakModal", "N_Constraining", "N_Complexity", "N_Negation"]
V = ["neg", "pos", "unc", "lit", "stm", "wkm", "con", "cpx", "nay"]
def table():
    c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2"); c.register("p", pd.DataFrame({"cik": ciks.astype(str), "j": np.arange(N)}))
    d = c.execute(f"""select p.j, x.FILING_DATE fd, x.CPR cpr, case when FORM_TYPE like '10-Q%' then '10q' else '10k' end f, N_Words w, N_Unique_Words u, {','.join(f'{a} {b}' for a, b in zip(WC, V))}, NetFileSize net, N_Exhibits ex, ACC_NUM an
        from read_csv('{W}/lm10x.csv', header=true, all_varchar=false) x join p on lpad(x.CIK::varchar,10,'0')=p.cik where FILING_DATE>=20080101 and FORM_TYPE in ('10-K','10-Q','10-KT','10-QT','10-K405') and N_Words>1000""").df()
    d["fd"] = pd.to_datetime(d.fd.astype(str)); d = d.sort_values(["fd", "j", "w"]).drop_duplicates(["j", "fd", "f"], keep="last").reset_index(drop=True); d["k"] = after_date(d.fd)
    for v in V: d["s_" + v] = 100 * d[v] / d.w
    d["lw"] = np.log(d.w); d["lu"] = np.log(d.u); d["lnet"] = np.log(d.net); d["lex"] = np.log1p(d.ex); K = ["lw", "lu", "lnet", "lex"] + ["s_" + v for v in V]
    p = d[["j", "f", "fd"] + K].rename(columns={k: k + "0" for k in K}); p["fp"] = p.fd; p["fd"] = p.fd + pd.Timedelta(days=365); d["fd"] = d.fd.astype("datetime64[ns]"); p["fd"] = p.fd.astype("datetime64[ns]")
    m = pd.merge_asof(d, p.sort_values("fd"), on="fd", by=["j", "f"], direction="nearest", tolerance=pd.Timedelta(days=60)); m = m[~(m.fp >= m.fd - pd.Timedelta(days=200))].reset_index(drop=True)
    for k in K: m["d_" + k] = m[k] - m[k + "0"]
    # size of the change: mean absolute yearly change of every share, each scaled by its spread in the two years before (no later data)
    z = np.zeros(len(m)); q = m.fd.dt.year
    for v in ["d_" + k for k in K]:
        sc = {Y: m[v][q.between(Y - 2, Y - 1) if Y > 2010 else q <= 2010].abs().median() for Y in q.unique()}; z += np.minimum(m[v].abs() / q.map(sc).clip(1e-6), 10)
    m["chg"] = np.where(m.fp.notna(), z / len(K), np.nan); m["tone"] = m.s_neg - m.s_pos; m["d_tone"] = m.d_s_neg - m.d_s_pos
    return m[["j", "k", "fd", "f", "an", "chg", "tone", "d_tone"] + K + ["d_" + k for k in K]]
if __name__ == "__main__":
    m = table(); m.to_parquet(W / "tone.parquet"); print(m.groupby([m.fd.dt.year, "f"]).size().unstack().T.to_string()); C = [c for c in m.columns if c not in ("j", "k", "fd", "f", "an")]
    g = pd.read_parquet(W / "grid.parquet", columns=["t", "j"]).astype("int64"); g["o"] = np.arange(len(g)); X, nm = [], []
    for f, lim in (("10k", 270), ("10q", 90)):
        q = m[m.f == f][["j", "k"] + C].sort_values("k").astype({"j": "int64", "k": "int64"}); X.append(pd.merge_asof(g.sort_values("t"), q, left_on="t", right_on="k", by="j", tolerance=lim).sort_values("o")[C].values.astype("f4")); nm += [f"{f}_{c}" for c in C]
    X = np.column_stack(X); np.savez(W / "ftone.npz", X=X, names=np.array(nm)); print(X.shape)
    e = features(m[m.chg.notna()][["j", "k", "f"] + C], hs=(21, 63, 126)); e.to_parquet(W / "e_tone.parquet"); e = e[(e.p >= 3) & (e.mc >= 3e8) & ~(e.dv20 < 2e6)]
    for f in ("10k", "10q"):
        q = e[e.f == f]; qt = q.k // 63
        for c in ["chg", "tone", "d_tone", "d_lw", "d_lu", "d_lex"] + [x for x in C if x.startswith("d_s_")]:
            r = q.groupby(qt)[c].rank(pct=True); o = []
            for a, b in ((0, .1), (.1, .5), (.5, .9), (.9, 1)): s = (r > a) & (r <= b); o.append("%5.2f(%4.1f)" % (100 * tstat(q.g63[s], q.k[s])[0], tstat(q.g63[s], q.k[s])[1]))
            s = r > .9; print(f, f"{c:8s} 63d by group:", " ".join(o), "| top tenth by period", " ".join("%.1f" % (100 * q.g63[s & q.y.between(a, b)].clip(-1, 3).mean()) for a, b in ((2009, 2013), (2014, 2018), (2019, 2022), (2023, 2026))), flush=True)
