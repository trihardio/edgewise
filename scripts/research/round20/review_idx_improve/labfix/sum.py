from lib import *
import glob
for f in ("ret_g", "ret_1g", "ret_1gfix"): r = pd.read_csv(ME / f"data/{f}.csv", index_col=0, parse_dates=True).iloc[:, 0]; show(f, r)
