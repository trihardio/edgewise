from lib import *
L = pd.read_parquet(D / "data/wide/list.parquet").drop_duplicates("t"); print(L.columns.tolist()); q = pd.read_parquet(D / "data/wide/q.parquet"); print(q.columns.tolist())
g = L[L.s.str.startswith("KXAAAGASCD")]; print(len(g), g.e.nunique(), "st", g.st.value_counts().to_dict(), "strikes an event", g.groupby("e").size().describe().round(1).to_dict(), "yes", (g.r == "yes").mean())
k = g[g.s == "KXAAAGASCDCA"].sort_values("close").tail(6); print(k.to_csv(index=False)); print("first close by series", pd.to_datetime(g.groupby("s").close.min(), unit="s").dt.strftime("%m-%d").value_counts().to_dict())
z = q[q.t.isin(g.t)]; print("quote rows", len(z)); z = z.merge(g[["t", "close"]], on="t"); z["h"] = ((z.close - z.ts) / 3600).round().astype(int); print("spread by hour", {h: (len(k), round(100 * float((k.ask - k.bid).median()), 1)) for h, k in z.groupby("h")})
