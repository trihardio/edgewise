"""Country ETFs against GDELT: does the tone, the conflict share or the amount of news about a country lead its stock market? Day d's news = first seen up to d 24:00 UTC, traded at the open of the
next US session after d (so news of Friday-Sunday is traded on Monday)."""
from lib2 import *
o, c, v = (pd.read_parquet(ME / f"data/etf_{k}.parquet") for k in "ocv"); g = pd.read_parquet(ME / "data/geo.parquet")
E = dict(BR="EWZ", JA="EWJ", GM="EWG", UK="EWU", CA="EWC", AS="EWA", MX="EWW", HK="EWH", TW="EWT", KS="EWY", SN="EWS", MY="EWM", TH="THD", ID="EIDO", RP="EPHE", IN="INDA", TU="TUR", SF="EZA", PL="EPOL", IT="EWI", SP="EWP", FR="EWQ", NL="EWN", SZ="EWL", SW="EWD", BE="EWK", AU="EWO", IS="EIS", AR="ARGT", CI="ECH", PE="EPU", CO="GXG", GR="GREK", CH="MCHI", VM="VNM", SA="KSA", QA="QAT", AE="UAE", NO="NORW", DA="EDEN", FI="EFNL", NZ="ENZL")
E = {k: s for k, s in E.items() if s in c}; d = c.index[c.index >= "2015-01-02"]; o, c = o.reindex(d), c.reindex(d); S = list(E.values())
r = (o.shift(-1) / o - 1)[S]; r = r.where(r.abs() < .5)                         # open to open, adjusted
cal = pd.date_range("2015-01-01", d[-1]); X = {k: g.pivot(index="d", columns="c", values=k).reindex(cal)[list(E)].rename(columns=E) for k in ("n", "m", "tone", "gold", "mc", "vc", "prot", "tbus", "nbus")}
w = lambda x, n: x.rolling(n, min_periods=max(2, n // 2)).sum(); F = {}
sh = X["n"].div(X["n"].sum(axis=1), axis=0)                                  # share of the world's news
for a, b in ((3, 28), (7, 56), (28, 182), (91, 364)):
    tn = w(X["tone"] * X["n"], a) / w(X["n"], a); t2 = w(X["tone"] * X["n"], b) / w(X["n"], b); F[f"tone {a}-{b}"] = tn - t2; F[f"att {a}-{b}"] = np.log(sh.rolling(a, min_periods=2).mean() / sh.rolling(b, min_periods=b // 2).mean())
    F[f"conf {a}-{b}"] = -(w(X["mc"], a) / w(X["n"], a) - w(X["mc"], b) / w(X["n"], b)); F[f"gold {a}-{b}"] = w(X["gold"] * X["n"], a) / w(X["n"], a) - w(X["gold"] * X["n"], b) / w(X["n"], b); F[f"bus {a}-{b}"] = w(X["tbus"], a) / w(X["nbus"], a) - w(X["tbus"], b) / w(X["nbus"], b)
sel = np.searchsorted(cal, d) ; has = r.notna(); P = c[S]; out = {}; COST = .0010                                                                          # 5 bp + about 5 bp half spread for the small country funds
def book(Z, H, q=.2, k=1, ls=True):
    rk = Z.where(has).rank(axis=1, pct=True); n = has.sum(axis=1); L = (rk > 1 - q).astype(float); K = (rk <= q).astype(float); W = L.div(L.sum(axis=1), axis=0).fillna(0) - (K.div(K.sum(axis=1), axis=0).fillna(0) if ls else 0); W = W.rolling(H).mean().fillna(0)
    x = (W * r).sum(axis=1) - k * COST * W.diff().abs().sum(axis=1).fillna(0) - (W.clip(upper=0).abs().sum(axis=1) * .01 / 252 if ls else 0); return x["2016-01-01":]
al = {}
for nm, f in F.items():
    # the value known before the open of d is the one of calendar day d-1
    Z = f.shift(1).iloc[sel]; Z.index = d
    for H in (1, 5, 21, 63):
        x = book(Z, H); al[f"{nm} H{H}"] = x; g0 = st(book(Z, H, k=0), 252)["sr"]; lg = st(book(Z, H, ls=False) - r.mean(axis=1)["2016-01-01":], 252)["sr"]; s = log("gdelt_country", f"{nm} H{H}", x, 252); print(f"{nm:14} H{H:2} net{s['sr']:5.2f} gross{g0:5.2f} long-minus-mean{lg:5.2f} | {yrs(x)}", flush=True)
D = pd.DataFrame(al); D = pd.concat([D, (-D).add_prefix("inv ")], axis=1) if False else D; x, nm = roll_pick(D, 2019, 252); show("rolling LS", x, 252); print(nm); D.to_parquet(ME / "out/geo1.parquet")
