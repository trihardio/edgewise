import pandas as pd, sys
t = pd.read_csv("scripts/research/round23/portfolio/accounts.csv"); t["name"] = t.name.str[:34]; pd.set_option("display.width", 300)
k = {"a": ["memecoins","account","name","plan","lo","hi","fall","bad","wm","wmbad","half","down","plan2","bad2","half2"], "b": ["memecoins","account","name","t_yr","t_sr","t_dd","t_wm","t_exbest","t_x2","add","add2","gain","glo","ghi","t"], "c": ["memecoins","account","name","g_day","g_week","g_month","x2_g_day","x2_g_week","x2_g_month","wd","wd_bad","run_day","run_day_bad","run_week","run_week_bad","run_month","run_month_bad"], "y": ["memecoins","account","name","t_years"]}[sys.argv[1]]
q = t[t.memecoins.astype(str) == sys.argv[2]]; print(q[k[1:]].round(1).to_string(index=False))
