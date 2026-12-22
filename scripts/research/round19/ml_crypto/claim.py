"""The strict number: yearly best 20 cells by past net Sharpe (data/T_choose.parquet), finished exactly like the all-cells book."""
from base import *
from core import band, vol_target
P = Panel(); T = pd.read_parquet(ME / "data/T_choose.parquet").astype(float); s = slice("2022", None); g = T.abs().sum(axis=1)[s].mean()
N = T / g; B = band(P, vol_target(P, T, .15), .0015); print("gross", round(g, 2), "targeted", round(B.abs().sum(axis=1)[s].mean(), 2))
m = pd.read_csv(ME.parent / "flowbook/returns_flow_machine.csv", index_col=0, parse_dates=True).ret; m.index = m.index if m.index.tz else m.index.tz_localize("UTC")
for nm, X in (("gross 1", N), ("15% target", B)):
    x = pnl(P, X)[s]; log("claim", f"chooser 20 {nm}", x); log("claim", f"chooser 20 {nm} 2x costs", pnl(P, X, 2)); log("claim", f"chooser 20 {nm} 1 day late", pnl(P, X, lag=2))
    y = (1 + x).groupby(x.index.year).prod(); e = x[x.index.year != y.idxmax()]; b = m.reindex(x.index).fillna(0); r = x - x.cov(b) / b.var() * b
    print("   without best year", round(((1 + e).prod() ** (365 / len(e)) - 1) * 100, 1), "corr machine", round(x.corr(b), 2), "alpha %", round(r.mean() * 36500, 1), "t", round(r.mean() / r.std() * len(r) ** .5, 2)); log("claim", f"   half machine half chooser {nm}", (x + b) / 2)
    x.rename("ret").rename_axis("date").to_csv(ME / f"returns_ml_chooser{'_gross1' if nm == 'gross 1' else '_vol15'}.csv")
