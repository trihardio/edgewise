"""Facts: what the strongest fifth by 20 sessions earns next, by market state, split in overnight, open to average, average to close; by names the Vote Book wants, tick size, value, r5."""
from fs import *
C, O, U, tk = m("C"), m("O"), m("U"), m("tick"); r20 = lagk(20); p20 = prank(r20); W = np.load(I20 / "data/W_claim.npy", mmap_mode="r"); S = roll_rank(pd.Series(BR).rolling(5).mean()); q = np.ceil(S * 5); A, B = at("2008-01-01"), T - 25
f = {n: fwd(n, 1) for n in (5, 10, 20)}; VW = d_("VW")
nx = lambda a, h=1: np.vstack([a[h:], np.full((h, N), np.nan, "float32")])
O1, V1, C1 = nx(O), nx(VW), nx(C)
def dayt(mask, x, every=5):
    d = np.array([np.nanmean(x[t][mask[t]]) if mask[t].sum() >= 3 else np.nan for t in range(A, B, every)]); d = d[np.isfinite(d)]; return 100 * d.mean() if len(d) else np.nan, d.mean() / d.std() * len(d) ** .5 if len(d) > 3 else np.nan, len(d)
def row(n, mask, x, half=False):
    out = []
    for k in range(1, 6): v, tt, c = dayt(mask & (q == k)[:, None], x); out.append(f"{v:+.2f}({tt:+.1f},{c})")
    print(f"{n:38s}", " ".join(out), flush=True)
top = U & (p20 > .8); print("cols: market state fifth (own 3-year rank of breadth), worst to best; % per period (t over independent weeks, weeks). from close t+1")
row("pool, 5d", U, f[5]); row("top fifth r20, 5d", top, f[5]); row("top fifth, 20d", top, f[20])
for a, b in (("2008", "2014"), ("2014", "2020"), ("2020", "2024"), ("2024", "2027")):
    k = np.zeros((T, 1), bool); k[at(a + "-01-01"):at(b + "-01-01")] = 1; row(f" top {a}-{b}", top & k, f[5]); row(f" pool {a}-{b}", U & k, f[5])
post = np.zeros((T, 1), bool); post[at("2020-01-02"):] = 1
for nm, x in (("close to next open", O1 / C - 1), ("open to average", V1 / O1 - 1), ("average to close", C1 / V1 - 1), ("close+1 to close+2", nx(C, 2) / C1 - 1)): row(nm + " (2020+)", top & post, x); row("   pool", U & post, x)
row("top & Vote Book wants", top & (W > .015), f[5]); row("top & not wanted", top & ~(W > .015), f[5]); row("wanted, not top", U & ~top & (W > .015), f[5])
row("top, tick < .5%", top & (tk < .005), f[5]); row("top, tick .5-1%", top & (tk >= .005) & (tk < .01), f[5]); row("top, tick 1%+", top & (tk >= .01), f[5])
r5 = m("r5"); row("top, r5<0", top & (r5 < 0), f[5]); row("top, r5 0-10%", top & (r5 >= 0) & (r5 < .1), f[5]); row("top, r5 10%+", top & (r5 >= .1), f[5])
row("top tenth", U & (p20 > .9), f[5]); row("top 5%", U & (p20 > .95), f[5]); row("above 100d avg", top & (C > m("ma100")), f[5]); row("near high", top & (m("hi") > .95), f[5])
log("a1", 1, "fact tables of the strongest fifth by 20 sessions")
