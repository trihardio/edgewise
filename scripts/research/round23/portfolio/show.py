import sys, pandas as pd
d = pd.concat([pd.read_csv(f) for f in sys.argv[2:]]); d["name"] = d.name.str[:44]
print(d[d.account == sys.argv[1]][["low", "name", "plan", "bad", "half", "plan2", "bad2", "t_yr", "t_sr", "t_dd", "t_x2", "add", "a_lo", "a_hi", "add2", "gain", "glo", "ghi", "gain2"]].round(1).to_string(index=False, header=True))
