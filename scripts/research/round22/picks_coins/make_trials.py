"""trials.csv: every version tried, with its result where one number fits."""
from lib import *

T = []
add = lambda family, name, r=None, note="": T.append(dict(family=family, version=name, **({k: v for k, v in st(r["2022":]).items() if k in ("cagr", "sharpe", "dd")} if r is not None else {}), note=note))
for f, nm in (("c3.parquet", "score mix book, no stops (slice|mix|coins a side|days)"), ("f1.parquet", "pick book (score|stop|target|days|coins|size)")):
    R = pd.read_parquet(H / f"data/{f}")
    for c in R:
        add(nm, str(c), R[c].where(R[c] > -.99).fillna(0) if R[c].min() > -.99 else None, "ruined" if R[c].min() <= -.99 else "")
for f, nm in (("blind16_clean_2x.parquet", "the claim's 16 versions at double costs"), ("blind16.parquet", "facts picked each January, with the has-a-file trap"), ("blind16_clean.parquet", "facts picked each January, clean: THE CLAIM is their average")):
    R = pd.read_parquet(H / f"data/{f}")
    for c in R:
        add(nm, c, R[c])
P = pd.read_csv(H / "data/p1.csv")
for r in P.itertuples():
    T.append(dict(family="chart pattern on top of the rank", version=f"{r.pattern} {r.h} days", note=f"{r.on_top:+.2f}% against same-rank coins, t {r.t2}"))
r1 = pd.read_csv(H / "data/r1.csv")
for r in r1[r1.side == "PAIR"].itertuples():
    T.append(dict(family="stop and target plan", version=r.plan, sharpe=r.R, note=f"{r.avg:+.2f}% a slice, won {r.won:.0f}%"))
import re

for f, nm in (("s1.log", "ridge fit of all scores"), ("y1.log", "Bybit-only coins"), ("b7c.log", "extra families, clean"), ("b7.log", "extra families"), ("b8.log", "trap test"), ("f3.log", "stress of the hand-made rule"), ("f4.log", "stress of the blind rule"),
              ("f4c.log", "stress of the blind rule, clean"), ("f5.log", "hand-made score, clean"), ("f7.log", "short stops capped"), ("c5.log", "first stress"), ("c2.log", "rank correlation of one fact")):
    p = H / "data" / f
    for l in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        m = re.search(r"'cagr': (-?[\d.]+), 'sharpe': (-?[\d.]+), 'dd': ([\d.]+)", l)
        if m:
            T.append(dict(family=nm, version=l.split("{")[0].strip()[:80], cagr=float(m[1]), sharpe=float(m[2]), dd=float(m[3])))
        elif f == "y1.log" and "5 a side" in l:
            T.append(dict(family=nm, version=l.split("rank corr")[0].strip(), note="rank corr" + l.split("rank corr")[1].split(", {")[0]))
        elif f == "s1.log" and re.match(r"(all 20|books)", l):
            T.append(dict(family=nm, version=l.split("|")[0].strip(), note=l.split("|")[2].strip()))
        elif f == "c2.log" and re.match(r"\s*(1|7|14)\s+\w+\s+-?\d", l):
            q = l.split()
            T.append(dict(family=nm, version=f"{q[1]} {q[0]} days", note=f"rank corr {q[2]}%, t {q[3]}; best minus worst tenth {q[4]}%, t {q[5]}"))
D = pd.DataFrame(T)
D.to_csv(H / "trials.csv", index=False)
print(len(D), D.family.value_counts().to_dict())
