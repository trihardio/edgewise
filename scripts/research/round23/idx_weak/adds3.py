"""The three books with the flag (and Rescue alone) as a seventh book beside the six. 2x costs: the flat charge that lands on the 2x result of fresh.py."""
from adds import *
g = lambda f: pd.read_csv(ME / f, index_col=0, parse_dates=True).ret; a, r = g("returns_three_books_flag.csv"), g("returns_rescue_flag.csv")
judge({"three": (a, a - (np.log(1.244) - np.log(1.200)) / 242, "IDR"), "rescue_f": (r, r - (np.log(1.329) - np.log(1.269)) / 242, "IDR")}, menus={"six + three books, flag": N6 + ["three"], "six + Rescue, flag": N6 + ["rescue_f"], "three for Neural Three": [x if x != "three_new" else "three" for x in N6]})
