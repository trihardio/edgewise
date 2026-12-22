"""Return files. Scorecard with the measured spread, idle money in SPY; lock-up book; the two on one account."""
import sim as S
from ridge2 import *
z = np.load(D / "Q.npz"); Q = {h: z[str(h)] for h in H}; SP = pd.Series(etf("SPY")[a:], d); L = pd.read_csv(D / "lock_roll.csv", index_col=0, parse_dates=True).ret.reindex(d).fillna(0); m = d >= "2014"
def over(**k):
    r = [sim(cool(f.assign(q=Q[h])[Q[h] >= t]), h, sl, rank="q", a=a, detail=True, **k) for h in H for t in TOP for sl in SL]; s = pd.concat([x[0] for x in r], axis=1).mean(axis=1); ex = pd.Series(np.mean([x[2] for x in r], 0), d); return s, s + SP * (1 - np.maximum(ex, ex.shift(1).fillna(0))).clip(0, 1) - ex.diff().abs().fillna(0) * .0005
S.SPREAD = True; s, o = over(); by = by_year(o); b = max(by, key=by.get); print("overlay, measured spread", stats(o), by, "| without", b, stats(o[o.index.year != b]), "| SPY without", stats(SP[SP.index.year != b])); print("2x cost", stats(over(mult=2)[1]), "| 1.5x", stats(over(mult=1.5)[1])); print("SPY", stats(SP), "SPY at same vol", stats(SP * o.std() / SP.std()), by_year(SP))
rng = np.random.default_rng(5); Q0 = Q; r = []
for _ in range(4): Q = {h: np.where(np.isfinite(Q0[h]), rng.random(len(f)), np.nan) for h in H}; r.append(stats(over()[1])["cagr"])
print("random insider buys + SPY", r); Q = Q0; print("2014 on: overlay", stats(o[m]), "overlay + lock-up", stats((o + L)[m]), by_year((o + L)[m]), "SPY + lock-up", stats((SP + L)[m]), "SPY", stats(SP[m]))
S.SPREAD = False; s0, o0 = over(); print("overlay, assumed cost", stats(o0))
for nm, x in (("insider_scorecard_measured_spread", s), ("insider_scorecard_spy", o), ("lockup_fade", L[m]), ("lockup_plus_scorecard_spy", (o + L)[m])): pd.DataFrame({"date": x.index.strftime("%Y-%m-%d"), "ret": x.values.round(6)}).to_csv(D.parent / f"returns_{nm}.csv", index=False)
