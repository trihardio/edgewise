"""Activist 13D events on closed-end funds still alive: return over the average fund after the filing. Bought at the close after the filing day."""
from cef import *
import glob
p = np.load(D / "cef_panel.npz"); ix = pd.DatetimeIndex(p["days"]); sy = list(p["syms"]); R, el, disc = p["R"], p["elig"], p["disc"]; T = len(ix); avg = np.nan_to_num(np.nanmean(np.where(np.roll(el, 2, 0), R, np.nan), 1))
x = pd.concat([pd.read_parquet(f) for f in glob.glob(str(D / "act_*.parquet"))]).drop_duplicates("an"); t = x.names.str.findall(r"\(([A-Z]{2,4})(?:,[^)]*)?\)"); x["s"] = t.map(lambda l: next((a for a in l if a in sy), None)); x = x.dropna(subset=["s"])
x["i"] = np.searchsorted(ix.values, pd.to_datetime(x.fd).values.astype("datetime64[ns]")); x["j"] = x.s.map(sy.index); x = x[(x.i > 300) & (x.i < T - 2)].sort_values("i"); x["first"] = ~x.duplicated(["who", "s"]); x["y"] = ix[x.i].year
c = np.vstack([np.zeros((1, R.shape[1])), np.cumsum(np.log1p(R), 0, dtype="f8")]); ca = np.r_[0, np.cumsum(np.log1p(avg))]
for h in (5, 20, 60, 120, 250): x[f"r{h}"] = [(np.exp(c[min(T, i + 2 + h), j] - c[i + 2, j]) - np.exp(ca[min(T, i + 2 + h)] - ca[i + 2])) if i + 2 + h <= T else np.nan for i, j in zip(x.i, x.j)]
x["pre60"] = [c[i + 1, j] - c[i - 59, j] - ca[i + 1] + ca[i - 59] for i, j in zip(x.i, x.j)]; x["disc"] = [disc[i - 1, j] for i, j in zip(x.i, x.j)]; x.to_parquet(D / "act_ev.parquet")
def line(n, g): print(f"{n:30} n {len(g):4} funds {g.s.nunique():3} months {g.i.floordiv(21).nunique():3} disc {100*g.disc.median():5.1f} pre60 {100*g.pre60.mean():5.1f} | " + " ".join(f"{h}d {100*g[f'r{h}'].mean():5.2f}(t{g[f'r{h}'].mean()/g[f'r{h}'].std()*g[f'r{h}'].notna().sum()**.5:4.1f})" for h in (5, 20, 60, 120, 250)))
print(x.form.value_counts().to_dict()); line("all", x); line("first by this activist", x[x["first"]])
for w, g in x.groupby("who"): line(w[:28], g)
line("Saba first", x[x["first"] & x.who.str.startswith("Saba")]); line("disc < -8%", x[x.disc < -.08]); line("disc > -4%", x[x.disc > -.04])
for a, b in ((2003, 2010), (2011, 2015), (2016, 2020), (2021, 2026)): line(f"{a}-{b}", x[x.y.between(a, b)])
