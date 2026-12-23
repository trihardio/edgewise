"""Robustness of two plain versions of the net and the luck checks."""
from fnet import *
def comb(x, ps): return sum(x[p][0] for p in ps)/len(ps), sum(x[p][1] for p in ps)/len(ps), pd.concat([x[p][2] for p in ps])
A = [(m, 1, 0, 48, None) for m in (5, 7, 10, 14)]
line("robust", "ladder 5/7/10/14 12h base", comb(run(A), A)); line("robust", "  2x costs", comb(run(A, k=2), A)); line("robust", "  must trade 1% through", comb(run(A, thru=.01), A)); line("robust", "  priced one bar late", comb(run(A, lat=1), A)); line("robust", "  priced 1h late", comb(run(A, lat=4), A))
B = [(m, 4, 0, 48, None) for m in (5, 7, 10, 14)]; line("robust", "  re-priced hourly", comb(run(B), B)); B = [(m, 16, 0, 48, None) for m in (5, 7, 10, 14)]; line("robust", "  re-priced every 4h", comb(run(B), B)); B = [(m, 96, 0, 48, None) for m in (5, 7, 10, 14)]; line("robust", "  re-priced daily", comb(run(B), B))
line("robust", "  top 40", comb(run(A, top=40), A)); line("robust", "  top 20", comb(run(A, top=20), A))
x = comb(run(A), A); r = x[2]; g = (r.r/100/4).groupby(r.t//96).sum().sort_values(ascending=False); print("fill days", len(g), "sum of days", round(g.sum()*100, 1), "without best 5", round(g[5:].sum()*100, 1), "without best 10", round(g[10:].sum()*100, 1), "without best 20", round(g[20:].sum()*100, 1), "share of days positive", round((g > 0).mean(), 2))
# clusters: fills less than 24h apart are one event
u = np.sort(r.t.unique()); ev = np.cumsum(np.append(0, np.diff(u) > 96)); print("events 24h apart:", ev[-1]+1, "events with 20+ fills:", int((r.groupby(r.t.map(dict(zip(u, ev)))).size() >= 80).sum()))
# luck: same fill clusters moved to random days, bought at market at the bar's open, held as long
o15 = {}; rng = np.random.default_rng(1); r10 = r.reset_index(drop=True); ids = r10.i.unique(); O_ = {i: bars(i).open.to_numpy() for i in ids}; day = r10.t//96; ud = day.unique(); tot = []
for s in range(200):
    sh = dict(zip(ud, rng.integers(-30, 31, len(ud)))); t2 = r10.t.to_numpy()+np.array([sh[q] for q in day])*96; p = 0; val = np.full(len(r10), np.nan)
    for i in ids: m = (r10.i == i).to_numpy(); a = np.clip(t2[m], 0, T4-50); val[m] = O_[i][a+48]/O_[i][a]-1-2*COST[i]
    tot.append(np.nansum(val)/400)
print("random days, same coins and holding: sum of 7 years mean", round(np.mean(tot)*100, 1), "% best of 200", round(max(tot)*100, 1), "% against", round(r.r.sum()/4, 1), "%")
val = np.full(len(r10), np.nan)
for i in ids: m = (r10.i == i).to_numpy(); a = r10.t.to_numpy()[m]; val[m] = O_[i][np.minimum(a+49, T4-1)]/O_[i][a+1]-1-2*COST[i]
print("same coins bought at market one bar after the fill: mean", round(np.nanmean(val)*1e4), "bp against", round(r.r.mean()*1e4), "bp; sum", round(np.nansum(val)/4, 1), "%")
