from core import *
print("fee", FEE.shape, "hs", HSP.shape, HSM.shape, "drug cos", DRUG.sum(), "Yahoo", (DRUG & (SRC == 1)).sum())
K = pd.read_parquet(U / "k8.parquet", columns=["j", "am", "et", "items"]); K = K[DRUG[K.j.values]]; K["k"] = clock(K.et); K = K[(K.k > 25) & (K.k < T)]
K["items"] = K["items"].fillna("")
# per morning: union of the items of all filings since the last close; and per single filing
K["prev"] = days[K.k.values - 1]; since = (K.et.values >= K.prev.values.astype("datetime64[m]") + np.timedelta64(16 * 60, "m")); print("filings", len(K), "accepted after the close before", since.mean())
K = K[since & ~K.am]
has = lambda c: K["items"].str.contains(c, regex=False)
K["good"] = (has("8.01") | has("7.01")) & ~(has("2.02") | has("1.01") | has("3.02"))
g = K.groupby(["j", "k"]).agg(any_good=("good", "max"), n=("good", "size"), et=("et", "max"), items=("items", ",".join)).reset_index()
bad = g["items"].str.contains(r"2\.02|1\.01|3\.02"); g["clean"] = g.any_good & ~bad
g = facts(g[g.any_good]); g.to_parquet(ME / "data/evA.parquet"); print(len(g), "with an opening", g.gap.notna().sum())
m = (g.p0 >= 1) & g.mc.between(2e7, 2e9); print("in band", m.sum(), "with opening", (m & g.gap.notna()).sum(), "gap<=-10", (m & (g.gap <= -.1)).sum(), "clean", (m & (g.gap <= -.1) & g.clean).sum())
yr = days[g.k.values].astype("datetime64[Y]").astype(int) + 1970; g["yr"] = yr
print(g[m].groupby("yr").apply(lambda x: pd.Series(dict(n=len(x), no_open=x.gap.isna().mean().round(3), hit=(x.gap <= -.1).sum()))).T.to_string())
h = g[m & (g.gap <= -.1) & g.clean]; print(h[["p0", "mc", "dv", "fee", "hs", "op", "gap", "oc"]].describe().round(4).to_string())
