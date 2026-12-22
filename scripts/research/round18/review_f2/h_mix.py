"""F2 beside v10 (Rp 1bn tier): correlation and a half-half mix; F2's rank among the random books."""
from lib import *
o = {}; r = pd.read_csv(HERE / "out/random.csv")
for w in ("design", "sealed"):
    a = pd.read_csv(HERE / f"out/{w}_eq.csv", index_col=0, parse_dates=True)["eq"].pct_change(); b = pd.read_csv(HERE / f"out/v10_{w}.csv", index_col=0, parse_dates=True)["r"]; x = pd.concat([a, b], axis=1, keys=["F2", "v10"]).dropna()
    o[w] = dict(corr=round(x.corr().iloc[0, 1], 2), F2=st((1 + x.F2).cumprod()), v10=st((1 + x.v10).cumprod()), mix=st((1 + x.mean(axis=1)).cumprod()), v10_years=years((1 + x.v10).cumprod()))
    f = json.load(open(HERE / "out/base.json"))[w + "_1x"]; q = r[r.w == w]; o[w]["random_books_beaten_cagr_sharpe"] = [int((q.cagr < f["cagr"]).sum()), int((q.sharpe < f["sharpe"]).sum()), len(q)]
save("mix", o); print(json.dumps(o, default=float))
