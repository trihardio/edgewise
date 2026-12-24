"""Attack on the new three a day: are its largest wins real prices, how much do the few largest carry, and what were the worst account days?"""
import sys; sys.argv = ["final.py", "order"]
from final import *
o = top(NEW, L); k = YR >= Y0; f = M["f20"]; nm = np.load(D / "names.npy"); C, R, V = (np.load(D / f"{q}.npy", mmap_mode="r") for q in "CRV"); ii, cc = np.nonzero(k[:, None] & (o >= 0)); jj = o[ii, cc]; x = f[ii, jj]; g = np.isfinite(x); ii, jj, x = ii[g], jj[g], x[g]
s = pd.DataFrame(dict(day=days[T0:][ii], j=jj, x=x)); s["name"] = nm[s.j]; s["ep"] = s.name + s.day.dt.to_period("Q").astype(str); e = s.groupby("ep").agg(n=("x", "size"), mean=("x", "mean"), sum=("x", "sum"), first=("day", "min")).sort_values("sum", ascending=False)
print("picks", len(s), "mean", round(100 * s.x.mean(), 2), "stock-quarters", len(e)); print(e.head(12).assign(mean=lambda z: (100 * z["mean"]).round()).drop(columns="sum").to_string())
print("mean of stock-quarters", round(100 * e["mean"].mean(), 2), "| without the best 10 / 25 stock-quarters", [round(100 * s[~s.ep.isin(e.index[:q])].x.mean(), 2) for q in (10, 25)], "| each result capped at +30% / +50%", [round(100 * s.x.clip(upper=q).mean(), 2) for q in (.3, .5)])
a = f[k]; a = np.where(L[k], a, np.nan); print("app's three capped at +30% / +50%:", [round(100 * np.nanmean(np.minimum(np.take_along_axis(f, np.maximum(APP, 0), 1)[k][APP[k] >= 0], q)), 2) for q in (.3, .5)])
# quoted closes of the exchange against the table's total-return move over the 21 sessions, from 2020 (raw prices): a gap over 5 points is a split or dividend, listed
q = pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=["date", "code", "close"]); q["date"] = pd.to_datetime(q.date); w = q.pivot_table(index="date", columns="code", values="close").reindex(days)
z = s[(s.day >= w.dropna(how="all").index[0])].copy(); z["t"] = days.get_indexer(z.day); z = z[z.t + 21 < T]; z["tab"] = [C[j, t + 21] / C[j, t + 1] - 1 for j, t in zip(z.j, z.t)]; z["raw"] = [w[n].iloc[t + 21] / w[n].iloc[t + 1] - 1 if n in w and w[n].iloc[t + 1] > 0 else np.nan for n, t in zip(z.name, z.t)]; z = z.dropna(); d = (z.tab - z.raw).abs()
print("against the exchange's own closes since", z.day.min().date(), "picks", len(z), "gap over 5 points:", int((d > .05).sum()), z[d > .05].groupby("name").size().to_dict(), "median gap", round(float(d.median()), 5))
