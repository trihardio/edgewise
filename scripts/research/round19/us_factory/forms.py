"""Form-type factory: what a stock does over IWM after every kind of SEC filing, from the close of the first session after the filing day."""
from lib import *
import sys, glob
c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2; set timezone='UTC'")
E = c.execute(f"""select distinct cik, fd::date d, form t from '{D}/cat.parquet' where fd>='2010-01-04' and form not in ('4','3','5','4/A','3/A','5/A') qualify count(*) over (partition by form)>=250""").df()
E["j"] = np.searchsorted(ciks, E.cik); E["k"] = np.searchsorted(days, E.d.values.astype("datetime64[D]"), side="right"); E = E[(E.k > 25) & (E.k < T - 6)]; E = E[np.isfinite(P[E.k.values, E.j.values])]   # a price must print on the entry day, or the "fill" is a stale one
Pf = np.asfortranarray(pd.DataFrame(np.array(P)).ffill(limit=10).values.astype("f4")); E["p"] = Pf[E.k.values - 1, E.j.values]; E = E[E.p >= 2]
sh = pit_shares(); u = E[["cik", "k", "p"]].drop_duplicates(["cik", "k"]).copy(); mc = np.full(len(u), np.nan)
for n, (ci, k, p) in enumerate(zip(u.cik, u.k, u.p)):
    s = sh.get(ci)
    if s is not None:
        q = np.searchsorted(s[0], k, side="right") - 1
        if q >= 0: mc[n] = s[1][q] * p
u["mc"] = mc; E = E.merge(u[["cik", "k", "mc"]], on=["cik", "k"]); E.drop(columns=["cik", "d"]).to_parquet(D / "forms.parquet")
E = E[~(E.mc < 5e7)].sort_values(["t", "j", "k"]); g = E.groupby(["t", "j"]).k.diff(); E = E[~(g < 21)]
RT = terminal(R); L = np.zeros((T + 1, N), "f4", order="F"); np.cumsum(np.log1p(np.clip(RT, -.999, 5)), 0, out=L[1:]); del RT; I = np.r_[0, np.cumsum(np.log1p(etf("IWM")))]
for h in (5, 21, 63, 126):
    x = np.minimum(E.k.values + h, T - 1); E[f"r{h}"] = np.where(E.k + h < T, np.exp(L[x + 1, E.j] - L[E.k + 1, E.j]) - np.exp(I[x + 1] - I[E.k + 1]), np.nan)
E["mo"] = days[E.k.values].astype("datetime64[M]"); rows = []
def st(x, h): r = x[f"r{h}"].clip(-1, 2); m = r.groupby(x.mo).mean().dropna(); return round(100 * r.mean(), 2), round(float(m.mean() / m.std() * len(m) ** .5 / max(1, h / 21) ** .5), 1)
u = E.drop_duplicates(["j", "k"]); print("any filing", [st(u, h) for h in (5, 21, 63, 126)])
for t, x in E.groupby("t"):
    if len(x) < 200: continue
    o = [t, len(x)]
    for h in (5, 21, 63, 126): o += st(x, h)
    a = x[x.mo < np.datetime64("2018-01")]; b = x[x.mo >= np.datetime64("2018-01")]; o += [st(a, 21)[0] if len(a) > 50 else np.nan, st(b, 21)[0] if len(b) > 50 else np.nan, st(a, 126)[0] if len(a) > 50 else np.nan, st(b, 126)[0] if len(b) > 50 else np.nan]; rows.append(o)
Z = pd.DataFrame(rows, columns="t n m5 t5 m21 t21 m63 t63 m126 t126 a21 b21 a126 b126".split()); Z.to_csv(D / "forms_table.csv", index=False); print(len(Z), "types")
Z["s"] = Z[["t5", "t21", "t63", "t126"]].abs().max(axis=1); print(Z.sort_values("s", ascending=False).head(45).drop(columns="s").to_string(index=False))
