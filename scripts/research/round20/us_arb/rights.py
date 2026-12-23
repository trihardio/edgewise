"""Closed-end funds that sell new shares below net asset value through rights: return over the average fund from the prospectus on, and the Shield without them. Living funds only. SEC full-text search."""
import re; from oddlot_dl import hits; from stress import *     # before anything puts round 19's stress.py in front
f = D / "rights_hits.parquet"
if not f.exists():
    L = []
    for fm in ("497", "424B3", "424B2", "424B5", "N-2", "497AD"):
        for a, b in (("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31"), ("2020-01-01", "2026-12-22")):
            try: L.append(hits('"rights offering" "subscription price"', fm, a, b).assign(q=fm)); print(fm, a, len(L[-1]), flush=True)
            except SystemExit as e: print(e, flush=True)
    pd.concat(L).to_parquet(f)
x = pd.read_parquet(f).drop_duplicates("an"); p = np.load(D / "cef_panel.npz"); ix = pd.DatetimeIndex(p["days"]); sy = list(p["syms"]); R, el, disc = p["R"], p["elig"], p["disc"]; T = len(ix); avg = np.nan_to_num(np.nanmean(np.where(np.roll(el, 2, 0), R, np.nan), 1))
m = re.compile(r"\(([A-Z][A-Z, \-]*)\)"); x["s"] = x["name"].map(lambda n: next((t for g in m.findall(n) for t in re.split(r"[, ]+", g) if t in sy), None))
x = x.dropna(subset=["s"]); x["i"] = np.searchsorted(ix.values, pd.to_datetime(x.fd).values.astype("datetime64[ns]")); x["j"] = x.s.map(sy.index); x = x[(x.i > 80) & (x.i < T - 5)]; c = np.vstack([np.zeros((1, R.shape[1])), np.cumsum(np.log1p(R) - np.log1p(avg)[:, None], 0, dtype="f8")]); out = []
def ev(z): z = z.sort_values(["s", "i"]); return z[z.groupby("s").i.diff().fillna(999) > 60]
def line(n, z): print(f"{n:26} n {len(z):4} funds {z.s.nunique():3} before20 {100*np.mean([c[i, j]-c[i-20, j] for i, j in zip(z.i, z.j)]):6.2f} |", " ".join(f"{a}-{b}d {100*np.mean(v):5.2f}(t{np.mean(v)/np.std(v)*len(v)**.5:4.1f})" for a, b in ((0, 5), (0, 10), (0, 25), (25, 45), (25, 85)) for v in [[c[min(T, i + 2 + b), j] - c[min(T, i + 2 + a), j] for i, j in zip(z.i, z.j)]]))
pr = ev(x[x.q != "N-2"]); line("prospectus", pr); line("N-2 filing", ev(x[x.q == "N-2"]))
for a, b in ((2004, 2013), (2014, 2019), (2020, 2026)): line(f"prospectus {a}-{b}", pr[pd.to_datetime(pr.fd).dt.year.between(a, b)])
pr[["s", "fd", "i", "j"]].to_parquet(D / "rights_ev.parquet")
e = np.where(elig, ens, np.nan); y, _ = one(e); show("fixed setting", y)
for a, b in ((0, 25), (0, 15)):
    z = e.copy()
    for i, j in zip(pr.i, pr.j): z[i + a:i + b, j] = np.nan
    show(f"  never holds a fund days {a} to {b} of its rights sale", one(z)[0])
z = e.copy()
for i, j in zip(pr.i, pr.j): z[i + 25:i + 45, j] += .02
show("  prefers funds after the sale ends", one(z)[0])
