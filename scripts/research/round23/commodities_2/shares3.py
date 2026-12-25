"""Is it China, or any commodity trend? Western goods as the signal on the same shares; start days; the yearly choice; without the best names; dollars per side."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from shares2 import *
from base import west
_, w, _ = west(); w = w.reindex(ix); f_ = funds()[0].reindex(ix)
WM = dict(VALE="COPPER", BHP="COPPER", RIO="COPPER", CLF="COPPER", NUE="COPPER", STLD="COPPER", CMC="COPPER", SLX="COPPER", HCC="COPPER", TECK="COPPER", AMR="COPPER", FCX="COPPER", SCCO="COPPER", COPX="COPPER", AA="AL", CENX="AL", LYB="CRUDE_W", DOW="CRUDE_W", WLK="CRUDE_W", MEOH="GAS_US", CF="CORN", NTR="CORN", SUZ="COPPER", BG="SOYBEAN", ADM="SOYBEAN", ALB="COPPER", SQM="COPPER", LIT="COPPER", TAN="SILVER")
W2 = w.assign(AL=f_["ALUM.L"]); allw = w[["COPPER", "CRUDE_W", "SILVER", "SOYBEAN", "CORN", "GAS_US"]]
def ws(n): s = nz(roll(W2, n)); return pd.DataFrame({a: s[WM[a]] for a in names if a in WM}).reindex(columns=names).where(E.notna())
mean_cn = lambda n: pd.DataFrame({a: nz(roll(cr.sub(fx, axis=0)[goods], n)).mean(axis=1) for a in names}).where(E.notna())
print(" " * 52, "05-11  12-17  18-24Q1  since  all   2x"); a = out("China, 21 63 126 together", avg(sig)); c = out("Western goods as the signal", avg(ws).shift(1)); d = out("one number: average of all Chinese goods", avg(mean_cn)); g = out("China less the average of all Chinese goods", avg(lambda n: sig(n) - mean_cn(n)))
j = pd.concat([a, c, b], axis=1).dropna().set_axis(["a", "c", "b"], axis=1); X = np.column_stack([np.ones(len(j)), j.c, j.b]); be, *_ = np.linalg.lstsq(X, j.a, rcond=None); e = j.a - X @ be; se = (np.linalg.inv(X.T @ X) * e.var()).diagonal() ** .5; print("   China beside Western goods and own trend: a year", round(100 * be[0] * 252, 1), "t", round(be[0] / se[0], 1), "betas", be[1:].round(2))
print("every start day, set every 5, 21 sessions without averaging:")
F = avg(sig); wt = (F / v).fillna(0); wt = wt.div(wt.abs().sum(axis=1).rolling(60, min_periods=1).mean().shift(1).clip(lower=1e-9), axis=0).fillna(0).clip(-.3, .3); k = np.arange(len(wt))
for N_ in (5, 21):
    o = []
    for s in range(N_): h = wt.where(pd.Series(k % N_ == s, wt.index)).ffill().fillna(0).shift(1).fillna(0); o.append(sr(live((h * E.fillna(0)).sum(axis=1) - h.diff().abs().sum(axis=1) * .0006 - h.clip(upper=0).abs().sum(axis=1) * .01 / 252)))
    print(f"   {N_} sessions: mean {np.mean(o):.2f}, worst {min(o):.2f}, best {max(o):.2f}")
VER = {(n, rk): live(bk(dm(sig(n)) if rk else sig(n))[1]) for n in (5, 10, 21, 42, 63, 126, 252) for rk in (0, 1)}; Y1 = {q_: live(bk(dm(sig(q_[0])) if q_[1] else sig(q_[0]))[0]) for q_ in VER}
for q_, y in Y1.items(): log("shares", f"version {q_}", y, VER[q_])
o1, o2 = [], []
for yr in range(2010, 2027): s_ = {q_: sr(y[:f"{yr-1}"]) for q_, y in VER.items()}; best = max(s_, key=s_.get); o1.append(Y1[best][str(yr)]); o2.append(pd.concat([Y1[x_][str(yr)] for x_ in sorted(s_, key=s_.get)[-5:]], axis=1).mean(axis=1))
o1, o2 = pd.concat(o1), pd.concat(o2); m14 = pd.concat(Y1.values(), axis=1).mean(axis=1)["2010":]; print(f"2010 on: best version picked each January {sr(o1):.2f}, best third {sr(o2):.2f}, all 14 averaged {sr(m14):.2f}, the claim {sr(a['2010':]):.2f}")
_, _, h = bk(F); pn = (h * E.fillna(0)).sum() / len(a) * 25200; print("gain by share, % a year:", pn.sort_values().round(1).to_dict()); top = pn.nlargest(3).index; y, y2, _ = bk(F.drop(columns=top).reindex(columns=names)); print("without the best three", list(top), round(sr(live(y)), 2)); print("gross", round(float(h.abs().sum(axis=1).mean()), 2), "net", round(float(h.sum(axis=1).mean()), 2), "long side", round(sr((h.clip(lower=0) * E.fillna(0)).sum(axis=1)["2006":]), 2), "short side", round(sr((h.clip(upper=0) * E.fillna(0)).sum(axis=1)["2006":]), 2), {k_: float(v_) for k_, v_ in stat(a).items()})
