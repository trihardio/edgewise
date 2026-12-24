"""What could break the coin list: flags a day late, the best coins removed, a borrow page merely existing as the flag, borrow over 100% without the unlocks, unlocks against the same coins at other dates. coin_stress.py <book>"""
import sys; b_ = sys.argv[1]; sys.argv = ["x"]
from coin_books import *; from coin_flags import R20, spells
F = pd.read_parquet(ME / "data/coin_flags.parquet"); T = {}
for x in sorted((R20 / "carry/data/borrow").glob("*.parquet")): T[bare(x.stem)] = pd.read_parquet(x).lend.sort_index().resample("D").mean()
T = pd.DataFrame(T); T.index = T.index.tz_localize(None); T = T.asfreq("D"); has = spells("has page", T.notna()); low = spells("page, cheap", T.notna() & (T < .5)); F = pd.concat([F, has, low])
D, names, W, lag, f = BOOKS[b_](); pos = {}; [pos.setdefault(bare(n), []).append(i) for i, n in enumerate(names)]; base = f(W)["2023":]; z0 = st(base); rng = np.random.default_rng(9)
def M(ks, late=0, skip=(), move=0):
    m = np.zeros(W.shape, bool)
    for q in F[F.kind.isin(ks)].itertuples():
        if q.coin in skip or q.d0 < D[0]: continue
        for j in pos.get(q.coin, ()): a = D.searchsorted(q.d0) + lag + late + move; m[max(a, 0):max(a + q.n, 0), j] = True
    return m
def show(l, m, c=1.): r = f(ban(W, m), c)["2023":]; s = base if c == 1 else f(W, c)["2023":]; z, z1 = st(r), st(s); d = r - s; print(f"{b_:7s} {l:34s} d_cagr {z[0] - z1[0]:+.1f} d_sh {z[1] - z1[1]:+.2f} t {d.mean() / d.std() * len(d) ** .5 if d.std() > 0 else 0:+.1f} | " + " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()), flush=True); return d
BU = ["borrow", "unlock30d5"]; m0 = M(BU); d0 = show("list", m0); show("list, flags one day late", M(BU, 1)); show("list, flags three days late", M(BU, 3)); show("borrow page exists", M(["has page"])); show("borrow page, under 50% a year", M(["page, cheap"])); show("unlock flags 90 days later", M(["unlock30d5"], move=90)); show("unlock flags 90 days earlier", M(["unlock30d5"], move=-90))
g = {}
for c in F[F.kind.isin(BU)].coin.unique():                         # which coins make the gain
    js = pos.get(c, ()); 
    if any((m0[:, j] & (W[:, j] > 1e-6)).any() for j in js): m = np.zeros(W.shape, bool); m[:, list(js)] = m0[:, list(js)]; g[c] = (f(ban(W, m))["2023":] - base).sum()
g = pd.Series(g).sort_values(ascending=False); print(b_, "coins that were hit", len(g), "helped by", (g > 0).sum(), "best", (100 * g.head(5)).round(1).to_dict(), "worst", (100 * g.tail(3)).round(1).to_dict()); show("list without its best 3 coins", M(BU, skip=set(g.index[:3]))); show("list without its best 5 coins", M(BU, skip=set(g.index[:5])))
