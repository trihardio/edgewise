"""Does the price of borrowing a coin (OKX loan rate) say where it goes next, beyond funding? Sample = the pages the carry lab saved (weeks after negative funding), so a screen, not a test."""
from notice_ev import *
T0 = pd.Timestamp("2019-12-01", tz="UTC"); op = np.load(S / "open.npy", mmap_mode="r"); fu = np.load(S / "fund.npy", mmap_mode="r"); NH = op.shape[1]; M = np.load(D / "mkt.npy"); rows = []
for f in sorted((S.parents[1] / "carry/data/borrow").glob("*.parquet")):
    if f.stem not in base: continue
    b = pd.read_parquet(f); b = b.iloc[:, 0] if b.shape[1] == 1 else b[[c for c in b.columns if "rate" in c.lower() or c == "r"][0]]; t = pd.to_datetime(b.index, utc=True) if not isinstance(b.index, pd.RangeIndex) else pd.to_datetime(pd.read_parquet(f).iloc[:, 0], unit="ms", utc=True)
    b = pd.Series(b.values, index=t).sort_index(); b = b[~b.index.duplicated()]; i = base[f.stem]; x = np.log(np.asarray(op[i], np.float64)); fd = np.asarray(fu[i], np.float64); d = b.resample("D").mean().dropna(); d1 = d.diff()
    for day, v in d.items():
        h = int((day + pd.Timedelta(days=1) - T0).total_seconds() // 3600)
        if h < 400 or h + 169 >= NH or not np.isfinite(x[h]): continue
        rows.append(dict(c=f.stem, day=day, v=v, dv=d1[day], f3=np.nansum(fd[h - 72:h]) / 3 * 365, mom=x[h] - x[h - 72] - M[h] + M[h - 72], **{f"r{k}": x[h + k] - x[h] - M[h + k] + M[h] for k in (24, 72, 168)}, **{f"c{k}": np.nansum(fd[h:h + k]) for k in (24, 72, 168)}))
z = pd.DataFrame(rows).dropna(subset=["r24"]); print(len(z), "coin days", z.c.nunique(), "coins", z.day.min(), z.day.max()); print(z[["v", "f3", "mom", "r24", "r168"]].corr("spearman").round(3).to_string())
def tab(c, bins):
    g = z.groupby(pd.cut(z[c], bins)); print(c); print((100 * g[["f3", "mom", "r24", "r72", "r168", "c168"]].mean()).round(2).assign(n=g.size(), days=g.day.nunique(), med168=100 * g.r168.median()).round(1).to_string())
tab("v", [-1, .02, .05, .1, .2, .5, 1, 99]); tab("dv", [-99, -.2, -.05, -.01, .01, .05, .2, 99])
q = z[z.f3 < -.3]; g = q.groupby(pd.cut(q.v / -q.f3, [-1, .1, .25, .5, 1, 99])); print("deep negative funding, loan rate as a share of it"); print((100 * g[["f3", "r24", "r72", "r168", "c168"]].mean()).round(1).assign(n=g.size(), days=g.day.nunique()).to_string())
