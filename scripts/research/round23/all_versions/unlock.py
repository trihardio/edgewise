"""Unlock Jump Short: the pick of each January among 80 versions (live) against the summed shorts of many versions, reviewer's engine (round19/review_shorts/unl.py) with December 2026 added."""
import sys, io, contextlib
from common import *
sys.path.insert(0, str(RES / "round19/wiring_unlock"))
with contextlib.redirect_stdout(io.StringIO()) as f: import pick_2027 as p27          # adds 1 to 21 December, builds the hedge
print(f.getvalue()[-700:]); unl, HD = p27.unl, p27.new_hedge; Gd = list(p27.Gd); lib = unl.lib
c = unl.c[unl.S.columns]; ret = (c / c.shift() - 1).fillna(0).to_numpy(); ff = unl.f[unl.S.columns].fillna(0).to_numpy(); idx = unl.idx
side = np.array([{"meme": .01, "alt": .001, "major": .0002}[lib.coin_class(k.split(":")[1])] + .0005 for k in unl.S.columns])
Wv, R = {}, {}
for g in Gd: r, w, _ = unl.run(*g[:3], hedge_=g[3], detail=True); Wv[g] = w.to_numpy(np.float32); R[g] = r
R = pd.DataFrame(R); R.columns = pd.MultiIndex.from_tuples(Gd); print("versions", len(Gd), "coins", len(unl.S.columns), idx[0].date(), idx[-1].date(), flush=True)
hr = {k: HD[k].reindex(idx).fillna(0).to_numpy() for k in ("alt", "btc")}; ht = HD.turn.reindex(idx).fillna(0).to_numpy()
def acct(ch, slip=1.):
    """summed shorts; the two hedge legs are summed by kind; every change of the sum is paid as in unl.run"""
    n = len(idx); W, ga, gb = np.zeros(ret.shape), np.zeros(n), np.zeros(n); yr = idx.year
    for y in np.unique(yr):
        m = yr == y; vs = ch(y) if callable(ch) else ch
        for g in vs:
            w = Wv[g][m]; W[m] += w / len(vs); s = w.sum(1) / len(vs)
            if g[3] == "alt": ga[m] += s
            else: gb[m] += s
    pv = lambda x, r: np.concatenate([np.zeros_like(x[:1]), (x * (1 + r))[:-1]])
    r = -(W * (ret - ff)).sum(1) - (np.abs(W - pv(W, ret)) * side * slip).sum(1)
    for g_, k, turn in ((ga, "alt", ht), (gb, "btc", 0 * ht)): r += g_ * (hr[k] - .0015 * turn) - np.abs(g_ - pv(g_, hr[k])) * .0015 * slip
    s = pd.Series(r, idx.tz_localize(None) if idx.tz else idx); s.attrs = {"gross": W[yr >= 2022].sum(1).mean(), "coins": (W[yr >= 2022] > 1e-4).sum(1).mean()}; return s
def past(y): x = R["2020-10-01":f"{y - 1}-12-31"]; return (x.mean() / x.std()).fillna(-9)
top = lambda k: (lambda y: [Gd[i] for i in np.argsort(-past(max(y, 2022)).to_numpy(), kind="stable")[:k]])
out = {}; C = lambda r: r["2022":]
v = Gd[0]; print("check, one version: largest gap a day", float((acct([v]) - R[v]).abs().max()), v)
def do(nm, ch, k):
    a, b = acct(ch), acct(ch, 2.); out[nm] = C(a); go("unlock_short", nm + f" [{a.attrs['coins']:.0f} coins, short {a.attrs['gross']:.2f}]", k, C(a), C(b)); return C(a)
live = do("pick each January (live)", top(1), 1); print({y: top(1)(y)[0] for y in range(2022, 2028) if y < 2027 or len(R["2026":])})
for nm, vs in {"all 80": Gd, "40: hedge alts": [g for g in Gd if g[3] == "alt"], "20: hedge alts, age 30": [g for g in Gd if g[3] == "alt" and g[2] == 30], "9: 21/30/45 days x 10/15/20%, age 30": [g for g in Gd if g[3] == "alt" and g[2] == 30 and g[0] in (21, 30, 45) and g[1] < .3],
               "4: 14/30/45/60... 20%, age 30": [g for g in Gd if g[3] == "alt" and g[2] == 30 and g[1] == .2], "4: 30 days, all jumps": [g for g in Gd if g[3] == "alt" and g[2] == 30 and g[0] == 30]}.items():
    r = do(nm, vs, len(vs)); print("   minus live, t:", *map(float, diff_t(r, live)), flush=True)
for k in (5, 10, 20): r = do(f"best {k} each January", top(k), k); print("   minus live, t:", *map(float, diff_t(r, live)), flush=True)
f = float(live.std() / out["all 80"].std()); print("all 80 at the live swings: x%.2f" % f); show("  scaled daily returns (leverage above 1 needs margin)", out["all 80"] * f)
pd.DataFrame(out).to_parquet(H / "data/unlock.parquet")
