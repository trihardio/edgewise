import pandas as pd, sys
D = pd.read_csv(f"out/heat_{sys.argv[1]}.csv"); print("port count cost cap cagr sh dd n nmax inv invmax d1 d1w d5 d5w stress stressW stwide first cnt")
for r in D.itertuples(): print(r.port, r.count_ if hasattr(r, "count_") else D["count"][r.Index].replace("matched", "match"), int(r.cost), *[f"{x:.1f}" for x in (r.cap, r.cagr)], f"{r.sh:.2f}", *[f"{x:.1f}" for x in (r.dd, r.n_avg, r.n_max, r.inv_avg, r.inv_max, r.d1, r.d1_worst, r.d5, r.d5_worst, r.st_max, r.st_worst, r.stw_max, r.first_max, r.cnt_max)])
