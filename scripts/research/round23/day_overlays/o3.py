"""Fix Clock inside the US broker account (currency margin about 3 to 5%, so 3x the US money needs 9 to 15%): what it adds by size and with a dearer round trip. Its returns already hold 0.6 bp commission and the full Dukascopy spread a round trip."""
from over import *
fx = pd.read_csv(H.parent / "review_wildcard/returns_fix_clock_as_coded.csv", parse_dates=["date"]).set_index("date").ret; n = (fx != 0)
print("days with a trade a year", round(n.sum() / 17.95, 0), "since 2017 a year", round(100 * fx["2017":].mean() * 261, 2))
x2 = float(np.log1p(fx).mean() * 261 - np.log(1 - .001))          # its review: -0.10% a year at double costs
def bk(k, extra=0.): return lambda R, c, a, b: (k * (fx - n * extra * 1e-4)["2015":], k * (fx - n * extra * 1e-4 - n * x2 / 261 * len(fx) / n.sum())["2015":], .5)
if __name__ == "__main__":
    rows = []; show(world(0), ("steady", "aggressive"), {"fix x1": bk(1), "fix x3": bk(3), "fix x3, +0.5 bp a trading day": bk(3, .5), "fix x5": bk(5)}, rows); pd.DataFrame(rows).to_csv(D / "o3.csv", index=False)
