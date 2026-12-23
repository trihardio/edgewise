"""Rolling chain on g1's books: each year the pick comes from earlier years only (from 2020-08). Compares gate families, pick rules and 2x costs."""
import numpy as np, pandas as pd, panel, lib
R = pd.concat([pd.read_parquet(panel.D / f"g1_{i}.parquet") for i in range(4)], axis=1).astype(float).fillna(0); one = R[[c for c in R if c.endswith("|1")]]; two = R[[c for c in R if c.endswith("|2")]]; two.columns = one.columns = [c[:-2] for c in one.columns] if list(c[:-2] for c in one) == list(c[:-2] for c in two) else None
sh = lambda x: x.mean()/x.std()*244**.5
def chain(cols, k=5, how="sharpe", src=one, y0=2022):
    out, pick = [], {}
    for y in range(y0, 2027):
        h = one.loc[:f"{y-1}-12-31", cols]; e = (1+h).cumprod(); s = sh(h) if how == "sharpe" else (e.iloc[-1]**(244/len(h))-1)/(1-e/e.cummax()).max() if how == "calmar" else e.iloc[-1]
        t = s.nlargest(k).index; pick[y] = list(t[:2]); out.append(src.loc[str(y), t].mean(axis=1))
    return pd.concat(out), pick
fam = {"all": lambda g: True, "tide": lambda g: g[0] == "z", "trend": lambda g: g[0] in "eb", "none": lambda g: g == "none"}; rows = []
for fn, q in fam.items():
    cols = [c for c in one if q(c.split("|")[1])]
    for k in (1, 5, 15):
        for how in ("sharpe", "calmar"):
            x, p = chain(cols, k, how); s = lib.stat(x); s2 = lib.stat(chain(cols, k, how, two)[0]); rows.append(dict(fam=fn, k=k, how=how, cagr=float(s["cagr"]), sh=float(s["sh"]), dd=float(s["dd"]), cagr2x=float(s2["cagr"]), **{str(a)[2:]: b for a, b in s["yr"].items()})); lib.log("chain", f"g2 {fn} k{k} {how}", "2022-26", str(s))
            if k == 5 and how == "sharpe": print(fn, p)
print(pd.DataFrame(rows).to_string(index=False))
a = pd.DataFrame({c: sh(one[c]["2022":]) for c in one}, index=["s"]).T; a["sig"], a["gate"], a["n"] = zip(*[c.split("|") for c in a.index]); print(a.pivot_table(index="gate", columns="sig", values="s", aggfunc="mean").round(2).to_string())
