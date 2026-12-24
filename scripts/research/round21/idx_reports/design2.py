"""Second family: keep a good report buyable for some sessions, and sell when the company's next report is not good. Same cut rule as design.py."""
import sys, itertools
import numpy as np, pandas as pd
import book as B
from facts_map import prank
CUT = int(sys.argv[1]) if len(sys.argv) > 1 else 2022
END = f"{CUT}-12-31"

if __name__ == "__main__":
    e = pd.read_parquet(B.D / f"scored_{CUT}.parquet"); e["s_both"] = e[["r_s_quality", "r_s_cheap"]].mean(axis=1, skipna=False); e["s_rich"] = e[["r_roe", "r_q4_p", "r_cfo_a", "r_sue_p", "r_om"]].mean(axis=1).where(e.r_g_np.notna())
    e = prank(e, ["s_both", "s_rich"]); e.to_parquet(B.D / f"scored_{CUT}.parquet"); out, rows = {}, []; rng = np.random.default_rng(1)
    e["r_s_RANDOM"] = rng.random(len(e)); st = lambda r: [B.L.st(r)[x] for x in ("cagr", "sh", "dd")]
    for n, q, tr, h, K, fr, nx in itertools.product(("quality", "cheap", "both", "rich", "RANDOM"), (.7, .85), ("none", "up", "hi"), (60, 120), (10, 20), (1, 10, 40), (False, True)):
        v = e["r_s_" + n].to_numpy(); ok = v >= q; key = f"{n}{q}|{tr}|{h}|{K}|fresh{fr}|{'next' if nx else 'time'}"
        if n == "RANDOM": rs = [B.book(e, w, w >= q, K=K, hold=h, trend=tr, fresh=fr, nextrep=nx)[:END] for w in (rng.random(len(e)) for _ in range(3))]; r = sum(rs) / 3; s = np.mean([st(x) for x in rs], axis=0)
        else: r = B.book(e, v, ok, K=K, hold=h, trend=tr, fresh=fr, nextrep=nx)[:END]; s = st(r)
        out[key] = r.astype("float32"); rows.append((n, q, tr, h, K, fr, nx, *s))
    pd.DataFrame(out).to_parquet(B.D / f"family2_{CUT}.parquet"); d = pd.DataFrame(rows, columns="score q trend hold K fresh nextrep cagr sh dd".split()); d.to_csv(B.D / f"family2_{CUT}.csv", index=False); pd.set_option("display.width", 200)
    for v in ("cagr", "sh"): print(v, d.pivot_table(index="score", columns=["trend", "q"], values=v).round(2)); print(d.pivot_table(index="score", columns=["fresh", "nextrep"], values=v).round(2)); print(d.pivot_table(index="score", columns=["hold", "K"], values=v).round(2))
