"""What each daily coin book made in December on the weights of december.py: traded at 00:00 UTC (Lean at 04:00) at the open, live costs, real funding."""
import env, sys
import numpy as np, pandas as pd
import accounts as ac
from luck import windows
from lemma.forwardtest import flow_book as fb, lean_all as la
D = env.HERE / "data"; H = pd.read_parquet(D / "h4.parquet").astype("float64")
F = pd.concat([pd.read_parquet(D / "funding_nov.parquet"), pd.read_parquet(D / "funding.parquet")]).drop_duplicates(["sym", "t"], keep="last"); F = F[F.t >= H.index[0]]
FR = F.assign(t=(F.t // 60000 * 60000)).pivot_table(index="t", columns="sym", values="rate", aggfunc="sum")
R = ac.load(); RULE = {v[0]: k for k, v in ac.A.items()}; res, daily = [], {}
for p in sorted(D.glob("dec_*.parquet")):
    n = p.stem[4:]; W = pd.read_parquet(p); off = 4 if "lean" in n else 0; cost = la.side_cost if n in ("lean_all", "gate_crowd") else fb.side_cost
    for mult in (1, 2):
        eq, q, rows, miss = 1.0, pd.Series(dtype=float), [], 0
        days = list(W.index) + [W.index[-1] + pd.Timedelta(days=1)]
        for a, b in zip(days, days[1:]):
            ta, tb = (int((x + pd.Timedelta(hours=off)).timestamp() * 1000) for x in (a, b))
            if ta not in H.index: continue
            if tb not in H.index: break
            pa, pb = H.loc[ta], H.loc[tb]; w = W.loc[a]; w = w[w.abs() > 0]; have = [s for s in w.index if s in pa.index and pa[s] > 0]; miss += w.abs().sum() - w[have].abs().sum(); w = w[have]
            held = (q * pa.reindex(q.index)).fillna(0) / eq if len(q) else q; tr = w.sub(held, fill_value=0).abs(); c = mult * float((tr * [cost(s) for s in tr.index]).sum())
            if not rows: c0 = c
            eq0 = eq; eq *= 1 - c; q = w * eq0 / pa[w.index]
            fr = FR[(FR.index > ta) & (FR.index <= tb)].reindex(columns=w.index).sum(); pr = float((w * (pb[w.index].fillna(pa[w.index]) / pa[w.index] - 1)).sum()); fu = -float((w * fr).sum())
            eq += eq0 * (pr + fu); rows.append((a, eq / eq0 - 1, pr, fu, c))
        t = pd.DataFrame(rows, columns=["day", "ret", "price", "fund", "cost"]).set_index("day")
        if mult == 1: base = t; first = c0
        else: twice = (1 + t.ret).prod() - 1
    x = base.ret.copy(); x.iloc[0] += first; daily[n] = x; g = lambda a, b: 100 * ((1 + x[a:b]).prod() - 1)
    r = R[RULE[n]] if n in RULE else None; m = len(x["2026-12-01":"2026-12-21"]); 
    row = dict(book=n, days=len(x), dec_1_21=g("2026-12-01", "2026-12-21"), dec_22_on=g("2026-12-22", "2026-12-31"), whole=g("2026-12-01", "2026-12-31"), price=100 * base.price.sum(), fund=100 * base.fund.sum(), cost=-100 * (base.cost.sum() - first), twice=100 * twice, missing=100 * miss / len(x))
    if r is not None:
        v = 100 * windows(r[(r.index >= "2022") & (r.index < "2026-12-01")], len(x)); row |= dict(sd=v.std(), mean=v.mean(), pct=100 * (v < row["whole"]).mean())
    res.append(row)
t = pd.DataFrame(res); print(t.round(2).to_csv(sep=" ", index=False)); X = pd.DataFrame(daily); X.index = X.index.tz_localize(None); X.to_csv(env.HERE / "december_daily.csv")
print("correlation of the books' December days", X.corr().round(1).to_csv(sep=" "))
