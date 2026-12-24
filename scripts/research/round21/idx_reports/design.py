"""The family of report books, every one logged. `design.py 2022` sees reports and prices to the end of 2022 only; `design.py 2026` runs the same family to the end."""
import sys, itertools
import numpy as np, pandas as pd
import book as B
from facts_map import prank
CUT = int(sys.argv[1]) if len(sys.argv) > 1 else 2022
END = f"{CUT}-12-31"


def scores(e):
    r = lambda *c: e[["r_" + x for x in c]].mean(axis=1, skipna=True).where(e["r_g_np"].notna())
    S = dict(growth=e.r_g_np, sue=e.r_sue_p, core=r("g_np", "g_sales", "d_om"), broad=r("g_np", "sue_p", "g_sales", "d_om", "accel", "d_cfo"),
             cheap=r("g_np", "sue_p", "g_sales", "d_om", "accel", "d_cfo", "ttm_p", "q4_p", "ttm_p", "q4_p"), quality=r("g_np", "sue_p", "acc", "cfo_a", "d_cfo", "roe"))
    for k, v in S.items(): e["s_" + k] = v
    e = prank(e, ["s_" + k for k in S])
    e["s_turn"] = e.r_sue_p.where(e.turn > 0); e["r_s_turn"] = np.where(e.turn > 0, 1., 0.)
    return e, list(S) + ["turn"]


if __name__ == "__main__":
    e = B.events(); e = e[e.time <= END].copy(); e, names = scores(e); e.to_parquet(B.D / f"scored_{CUT}.parquet"); out, rows = {}, []
    for n, q, tr, h, K, mg in itertools.product(names, (.8,), ("none", "up", "hi"), (20, 60, 120), (10, 20), ("none", "br4")):
        ok = (e["r_s_" + n] >= q).to_numpy(); r = B.book(e, e["r_s_" + n].to_numpy() if n != "turn" else e.s_turn.to_numpy(), ok, K=K, hold=h, trend=tr, mg=mg)[:END]
        key = f"{n}|{tr}|{h}|{K}|{mg}"; out[key] = r.astype("float32"); rows.append((n, tr, h, K, mg, *[B.L.st(r)[x] for x in ("cagr", "sh", "dd")]))
    for tr, h, K, mg in itertools.product(("none", "up", "hi"), (20, 60, 120), (10, 20), ("none", "br4")):          # control: any report, same filters, best of nothing: random order
        rs = [B.book(e, np.random.default_rng(s).random(len(e)), np.random.default_rng(100 + s).random(len(e)) < .2, K=K, hold=h, trend=tr, mg=mg)[:END] for s in range(5)]
        out[f"RANDOM|{tr}|{h}|{K}|{mg}"] = sum(rs) / 5; rows.append(("RANDOM", tr, h, K, mg, *[np.mean([B.L.st(r)[x] for r in rs]) for x in ("cagr", "sh", "dd")]))
    pd.DataFrame(out).to_parquet(B.D / f"family_{CUT}.parquet"); d = pd.DataFrame(rows, columns="score trend hold K gate cagr sh dd".split()); d.to_csv(B.D / f"family_{CUT}.csv", index=False)
    pd.set_option("display.width", 200); print(d.pivot_table(index="score", columns=["trend", "gate"], values="cagr").round(1)); print(d.pivot_table(index="score", columns=["hold", "K"], values="cagr").round(1)); print(d.pivot_table(index="score", columns=["trend", "gate"], values="sh").round(2))
