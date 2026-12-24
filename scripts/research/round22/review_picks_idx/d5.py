"""Version by version: the lab's 128 saved accounts against mine on the same scores."""
from d1 import *
A = Acc(); z = np.load(ME.parent / "picks_idx/data/persist.npz"); dd = pd.DatetimeIndex(z["days"]); V = [f"{f}|{w}|{h}|{g}" for f in FORMS for w in (1, 5, 10, 20) for h in (20, 40) for g in ("0.0", "0.4")]
L = F(z["r"].T, dd, V); M = pd.read_parquet(D / "d1_lab.parquet").reindex(dd); print("days only in the lab table", list(dd[M.isna().all(axis=1)].date)[:9]); M = M.fillna(0); a = "2016-01-01"; r = []
for v in V: x, y = stat(L[v].to_numpy("float64"), dd, a), stat(M[v].to_numpy("float64"), dd, a); r.append((x["cagr"], y["cagr"], x["sh"], y["sh"], x["dd"], y["dd"], L[v][a:].corr(M[v][a:]), L[v][a:].std() * 243 ** .5, M[v][a:].std() * 243 ** .5))
r = F(r, V, ["cagr_lab", "cagr_me", "sh_lab", "sh_me", "dd_lab", "dd_me", "corr", "vol_lab", "vol_me"]); print(r.median().round(3).to_dict()); print(r.iloc[::13].round(2).to_string())
v = "six 5%|1|20|0.0"; d = (M[v] - L[v])[a:]; print("largest daily gaps", {str(k.date()): (round(L[v][k], 4), round(M[v][k], 4)) for k in d.abs().nlargest(8).index}); print("gap by year", (100 * d.groupby(d.index.year).sum()).round(1).to_dict())
print("exposure lab", z["inv"].mean().round(2))
