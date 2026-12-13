import sys
sys.path.insert(0, "scripts/research/idx_round13")
import kaggle_bars as kb
import pandas as pd
m = kb.minutes("BBRI").tz_convert("Asia/Jakarta")
d = m.loc["2022-03-15"]
x = d.between_time("14:44", "15:16")
print(x[["open","high","low","close","volume"]].to_string())
