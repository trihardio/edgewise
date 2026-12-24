"""Daily panel of liquid US operating companies with everything known at the 09:30 open -> data/panel.parquet.
Liquid = 20-day mean dollar volume of the days BEFORE, so the list is the one of that date. Prices: Yahoo daily (yh.parquet), split adjusted."""
import duckdb, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; RS = H.parents[1]; D = H / "data"
z = np.load(RS / "round19/us_factory/data/panel.npz", allow_pickle=False)
m = pd.DataFrame({"sym": z["YS"].astype(str), "j": np.arange(len(z["YS"]))}); m = m[m.sym != ""].drop_duplicates("sym")
sp = pd.read_parquet(D / "pairs.parquet", columns=["symbol", "splits"])
rows = [(s, x["date"], float(x["price_factor"])) for s, l in zip(sp.symbol, sp.splits) if l is not None for x in l if x.get("price_factor")]
S = pd.DataFrame(rows, columns=["sym", "sd", "pf"]); S["sd"] = pd.to_datetime(S.sd, errors="coerce"); S = S.dropna()
c = duckdb.connect(); c.execute("set memory_limit='1800MB'"); c.execute("set preserve_insertion_order=false"); c.execute(f"set temp_directory='{D}/tmp'")
Y = RS / "round19/us_factory/data/yh.parquet"
c.execute(f"""create table p as with a as (
 select sym, d, o, h, l, c, v, row_number() over w n, lag(c) over w pc, lag(o) over w po, lag(d) over w pd, lag(c,2) over w pc2, lag(c,6) over w pc6, lag(c,21) over w pc21, lead(o) over w no, lead(c) over w nc,
  lead(c,5) over w nc5, lag(v) over w pv, lag(l) over w pl from (select y.* from '{Y}' y semi join m using(sym) where d>='2009-09-01' and o>0 and c>0) window w as (partition by sym order by d)),
 b as (select *, greatest(h,pc)-least(l,pc) tr from a),
 e as (select *, avg(ln(c/o)) over q io20, avg(ln(o/pc)) over q on20, avg(ln(c/o)) over q60 io60, avg(ln(o/pc)) over q60 on60, avg(ln(c/o)) over q250 io250, avg(ln(o/pc)) over q250 on250, lag((c-l)/nullif(h-l,0)) over w clv, avg(c*v) over q adv, avg(v) over q av, avg(tr) over (partition by sym order by d rows between 14 preceding and 1 preceding) atr,
   sum((o=h and h=l and l=c)::int) over q flat, max(h) over (partition by sym order by d rows between 252 preceding and 1 preceding) hh from b window w as (partition by sym order by d), q as (partition by sym order by d rows between 20 preceding and 1 preceding), q60 as (partition by sym order by d rows between 60 preceding and 1 preceding), q250 as (partition by sym order by d rows between 250 preceding and 1 preceding))
 select sym, d::timestamp d, o, h, l, c, v, pc, no, nc, nc5, adv, av, atr/pc atr, o/pc-1 gap, pc/po-1 pday, pc/pc2-1 pret, po/pc2-1 gap1, pl/pc2-1 plow, avg(ln(c/o)) over (partition by sym order by d rows between 5 preceding and 1 preceding) io5, pc/pc6-1 r5, pc/pc21-1 r20, pv/nullif(av,0) prv, pc/hh hh, v/nullif(av,0) rv, io20, on20, io60, on60, io250, on250, clv, n
 from e where n>30 and adv>=1e7 and flat<=2 and o>0 and h>0 and l>0 and v>0 and pc>0 and d>='2010-01-01' and date_diff('day',pd,d)<=6""")
x = c.sql("select * from p").df(); print(len(x), x.sym.nunique())
# raw price at the time = adjusted price / product of the later splits' factors
f = np.ones(len(x)); g = {k: (v.sd.values, v.pf.values) for k, v in S.groupby("sym")}
for s, ix in x.groupby("sym").indices.items():
    if s in g:
        sd, pf = g[s]; dd = x.d.values[ix]; k = np.ones(len(ix))
        for a, b in zip(sd, pf): k *= np.where(dd < a, b, 1.0)
        f[ix] = k
x["raw"] = (x.pc / f)
sp5 = c.sql(f"select d::timestamp d, o so, c sc, lag(c) over(order by d) spc from '{Y}' where sym='SPY' and d>='2009-12-01'").df(); qq = c.sql(f"select d::timestamp d, o qo, c qc, lag(c) over(order by d) qpc from '{Y}' where sym='QQQ' and d>='2009-12-01'").df()
x = x.merge(sp5, on="d", how="left").merge(qq, on="d", how="left"); x["sgap"] = x.so / x.spc - 1; x["sday"] = x.sc / x.so - 1; x["qgap"] = x.qo / x.qpc - 1; x["qday"] = x.qc / x.qo - 1; x = x.drop(columns=["so", "sc", "spc", "qo", "qc", "qpc"])
# company news readable before this open and after the last close (8-K acceptance time, New York)
k8 = pd.read_parquet(RS / "round20/us_text/data/k8.parquet", columns=["j", "et", "items"]); k8["et"] = pd.to_datetime(k8.et)
cal = np.sort(x.d.unique()); op = cal + np.timedelta64(9 * 60 + 30, "m"); i = np.searchsorted(op, k8.et.values, side="right"); ok = i < len(cal); k8 = k8[ok]; k8["d"] = cal[i[ok]]
k8["pre"] = k8.et >= pd.Series(np.concatenate([[np.datetime64("1990-01-01")], cal[:-1]])[i[ok]], index=k8.index) + pd.Timedelta(hours=16)
k8["er"] = k8["items"].str.contains("2.02", regex=False); a = k8[k8.pre].groupby(["j", "d"]).agg(er=("er", "max"), k8=("er", "size")).reset_index()
x = x.merge(m, on="sym", how="left").merge(a, on=["j", "d"], how="left"); x["er"] = x.er.astype("boolean").fillna(False).astype(bool); x["k8"] = x.k8.fillna(0).astype(int)
x = x.sort_values(["sym", "d"]); g = x.groupby("sym").er; x["erl"] = sum(g.shift(i).astype("float32").fillna(0) * w for i, w in ((1, 3), (2, 2), (3, 1), (4, 1), (5, 1))).clip(upper=3)
x["mg"] = x.groupby("d").gap.transform("median") ; hv = x[(x.atr > .05)].groupby("d").gap.mean().rename("hg"); x = x.merge(hv, on="d", how="left")
s = x.drop_duplicates("d")[["d", "sday", "sgap"]].sort_values("d"); tot = np.log1p(s.sday) + np.log1p(s.sgap); s["m20"] = tot.rolling(20).sum().shift(1); s["mv"] = tot.rolling(20).std().shift(1); s["mio5"] = np.log1p(s.sday).rolling(5).sum().shift(1); x = x.merge(s[["d", "m20", "mv", "mio5"]], on="d", how="left")
fl = x.select_dtypes("float64").columns; x[fl] = x[fl].astype("float32"); x.to_parquet(D / "panel.parquet"); print(x.groupby(x.d.dt.year).agg(n=("sym", "size"), s=("sym", "nunique"), er=("er", "sum"), g4=("gap", lambda g: (g.abs() >= .04).sum()), z=("gap", lambda g: (g == 0).mean())).to_string())
