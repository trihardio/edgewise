"""Sector prices with and without dividends; price errors."""
from rebuild import *
L = HERE.parent / "index_options"; sec = "XLK XLF XLE XLV XLI XLP XLU XLB XLY".split(); Z = pd.read_pickle(D / "rebuild.pkl"); idx, fut, al = Z["idx"], Z["fut"], Z["allowed"]
close, adj, cb = load(); q = pd.read_parquet(L / "data/px.parquet"); q = q[q.t.isin(sec)]; print(q.columns.tolist(), q.index[:1]); lp = q.pivot(columns="t", values="Close").reindex(idx)
R = lambda x: x[sec].reindex(idx).pct_change(fill_method=None)
a, b, c = R(lp), R(close), R(adj); print("lab vs my Close: mean abs", (a - b).abs().mean().mean(), "| lab vs my Adj", (a - c).abs().mean().mean(), "| biggest vs Adj", (a - c).abs().stack().nlargest(4).to_dict())
lw = pd.read_csv(L / "data/weight_published.csv", index_col=0, parse_dates=True)["weight"]; lab = pd.read_csv(L / "returns_calm_not_asleep.csv", index_col=0, parse_dates=True)["ret"]
rf = (close["^IRX"].reindex(idx).ffill().shift(1) / 100 / 252)["2010":]
for n, x in (("my Close (no dividends)", close), ("lab prices", lp)):
    v, k = keys(close, x, cb, idx); print(n, "rank gap to total-return rank", round((k["c21"][252] - Z["c"]["c21"][252]).abs().mean(), 4)); S = versions(v, k)[1]; W = choose(S, al, fut, idx)[0]; r, _ = book(W, fut, close)
    print("  ", stats(r), "exS", exs(r, rf), "2019+", exs(r["2019":], rf["2019":]), "corr lab ret", round(r.corr(lab), 4), "weight", round(W.clip(lower=0).round(1).reindex(lw.index).corr(lw), 4), years(r), flush=True)
    pd.to_pickle((W, r), D / f"close_{n[:3].strip()}.pkl")
