"""Corrected chain: BTC funding on perps, 10% a year borrow on the 2019-20 spot shorts. Also the same without the spot years."""
import pickle
import a5_chain as C5
from eng import *
C5.sp = pickle.load(open(H / "data/grid_spot_borrow.pkl", "rb")); R = C5.panel(True); c, _ = C5.chain(R); dec = pd.read_pickle(H / "data/dec_btc funding.pkl")["2026-12"]
full = pd.concat([c, dec]).astype(float); q = lambda n, r: print(f"{n:30s}", {k: v if isinstance(v, str) else round(float(v), 2) for k, v in stat(r).items()})
q("corrected 2019-Dec 2026", full); q("  to November", c); q("  perps only, from 2020-07", full[C5.J:]); q("  from 2022", full["2022":]); q("  2x", 2 * full)
y = (1 + full).groupby(full.index.year).prod(); b = y.idxmax(); q(f"  without {b}", full[full.index.year != b])
P, _ = C5.chain(R[C5.J:], y0=2021); q("chosen on perps only, 2021 on", pd.concat([P, dec]).astype(float)); q("  same days, chosen with spot", full["2021":])
full.rename("ret").rename_axis("date").pipe(lambda s: s.set_axis(s.index.date)).rename_axis("date").to_csv(H / "returns_failed_bounce_corrected.csv", float_format="%.6f")
for p in ("flowbook/returns_flow_v2.csv", "review_flowbook/rebuilt_flow_v2_fixed.csv"):
    f = pd.read_csv(H.parent / p, index_col=0, parse_dates=True).iloc[:, 0]; f.index = f.index.tz_localize("UTC") if f.index.tz is None else f.index; k = pd.concat([full["2021":], f], axis=1).dropna(); k.columns = list("bf")
    print(p, "corr %.2f" % k.corr().iloc[0, 1], "flow %.2f bounce %.2f half-half %.2f inverse-vol %.2f" % tuple(v.mean() / v.std() * 365 ** .5 for v in (k.f, k.b, k.mean(axis=1), (k / k.std()).mean(axis=1))))
