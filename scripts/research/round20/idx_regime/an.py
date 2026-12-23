from rg import *
def chain(R, I, k=40, start=2011, by="sharpe", first=None, sw=.014):
    """Each January: the k versions with the best Sharpe on all earlier years share the money next year. Turnover between the old and the new set pays a round trip on the invested part."""
    out, picks, old = [], {}, set()
    for y in range(start, R.index[-1].year + 1):
        h = R[first:str(y - 1)] if first else R.loc[:str(y - 1)]; x = h.to_numpy(); s = x.mean(0) / np.where(x.std(0) > 0, x.std(0), 9)
        if by == "calmar": m = mets(h); s = (m.cagr / m.dd.clip(lower=5)).to_numpy()
        p = np.argsort(-s)[:k]; r = R.iloc[:, p].loc[str(y)].mean(axis=1); r.iloc[0] -= sw * (1 - len(old & set(p)) / k) * float(I.iloc[:, p].loc[str(y)].iloc[0].mean()); out.append(r); picks[y] = p; old = set(p)
    return pd.concat(out), picks
def split(cols, names): return pd.DataFrame([c.split("|") for c in cols], cols, names)
if __name__ == "__main__":
    f = sys.argv[1]; R = pd.read_parquet(D / f"{f}_ret.parquet").astype(float); I = pd.read_parquet(D / f"{f}_inv.parquet").astype(float); T = split(R.columns, "s h ex c N tm nc".split()); T["g"] = T.s + T.h
    A = mets(R["2008":]).join(T); A["inv"] = I["2008":].mean(); A["cal"] = A.cagr / A.dd; A["e"] = mets(R["2008":"2016"]).sh; A["l"] = mets(R["2017":]).sh
    for k in ("s", "h", "ex", "c", "N", "tm", "nc"): print(A.groupby(k)[["cagr", "sh", "dd", "cal", "inv", "e", "l"]].median().round(2).to_string(header=k == "s"))
    print(A.groupby(["ex", "c"])[["cagr", "sh", "dd", "cal"]].median().round(2).to_string()); print("early/late corr", A.e.corr(A.l, "spearman").round(2)); B = books(R.index)
    for n, mask in (("all", A.s != ""), ("dial only", ~A.s.isin(["none", "br4", "x200"])), ("dial+exit", ~A.s.isin(["none", "br4", "x200"]) & (A.ex == "x")), ("no gate", A.s == "none"), ("br4", A.s == "br4"), ("x200", A.s == "x200")):
        k = min(40, int(mask.sum()) // 3); r, p = chain(R.loc[:, mask], I.loc[:, mask], k); show(n + f" best {k}", r); print("     inv", round(float(I.loc[:, mask].iloc[:, p[2026]].mean(axis=1)["2011":].mean()), 2), "corr leaders/neural/trend", B[["leaders", "neural", "trend"]].corrwith(r).round(2).tolist())
    q = A[(A.c == "lead") & (A.ex == "o")]; print("lead, entry gate only, median of 12:\n", q.groupby("g")[["cagr", "sh", "dd", "cal", "inv", "e", "l"]].median().round(2).sort_values("cal").to_string())
