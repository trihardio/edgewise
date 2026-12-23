"""Coins: DNS traffic to a project's own domains (Cisco Umbrella, used 2 days late) and GitHub activity of its organisation (used at the end of the same UTC day). Cross-section of Binance perps, 7 and 28 day holds."""
from lib2 import *
L, P = coins(); idx = P.idx.tz_localize(None); lr = np.log(P.c.where(P.c > 0)).diff(); r7, r28, r90 = (lr.rolling(n, min_periods=n // 2).sum() for n in (7, 28, 90)); S0 = "2020-07-01"; cal = pd.date_range("2017-01-01", idx[-1])
u = P.uni(200, 1e6); lq = np.log(P.med.where(P.med > 0)); F = {}
def grid(a, idc, m, val, how="sum"):
    """source rows -> calendar x symbol through the map id -> [symbols]"""
    x = a.pivot_table(index="d", columns=idc, values=val, aggfunc="sum").reindex(cal); out = {}
    for s, ks in m.items():
        k = [k for k in ks if k in x]
        if k: out[s] = x[k].sum(axis=1, min_count=1)
    return pd.DataFrame(out).reindex(columns=P.cols)
um = pd.read_csv(ME / "data/umb_coin_map.csv"); um = um.groupby("id").b.agg(list).to_dict(); a = pd.read_parquet(ME / "data/umb_coin.parquet"); a["one"] = 1 / a.mr
U = grid(a, "b", um, "s"); seen = grid(a, "b", um, "n"); day_ok = a.groupby("d").size().reindex(cal).fillna(0) > 0; U = U.where(day_ok, axis=0) if False else U.mul(day_ok.astype(float), axis=0).where(day_ok)
print("umbrella coins seen by year", (U > 0).groupby(U.index.year).any().sum(axis=1).to_dict())
def add(pre, X, lag, e, need):
    m = lambda n, s=0: X.shift(s).rolling(n, min_periods=int(n * .6)).mean()
    ok = (X > 0).rolling(91, min_periods=40).sum() >= need; g = {}
    g["7-28"] = np.log((m(7) + e) / (m(28, 7) + e)); g["28-91"] = np.log((m(28) + e) / (m(91, 28) + e)); g["91-364"] = np.log((m(91) + e) / (m(273, 91) + e)); g["lvl"] = np.log(m(28) + e)
    for k, z in g.items():
        z = z.where(ok).shift(lag).reindex(idx); z.index = P.idx; F[f"{pre} {k}"] = z.where(u)
add("dns", U, 2, .3, 30)
gm = pd.read_csv(ME / "data/map_coin.csv", keep_default_na=False).set_index("sym").gh; gm = {s: g.split("|")[:3] for s, g in gm.items() if g}; h = pd.read_parquet(ME / "data/gh.parquet").groupby(["o", "d"]).sum().reset_index()
for k, e, need in (("star", .3, 10), ("push", 1, 20), ("devs", .5, 20), ("ppl", 1, 20), ("fork", .1, 5)):
    X = grid(h, "o", gm, k); X = X.where(X.notna() | X.columns.isin([])).fillna(0).loc["2019-01-01":].reindex(cal); add("gh " + k, X, 0, e, need)
for k in list(F):
    if k.endswith("lvl"): F[k.replace("lvl", "cheap")] = resid(F[k], [lq, r90]); 
    else: F[k + " res"] = resid(F[k], [r7, r28, r90, lq])
n = {k: int(F[k].notna().sum(axis=1)["2023"].median()) for k in F}; print(n); R = {}
for k, S in F.items():
    for H in (7, 28):
        T = L.hold(L.fifths(P, S, q=.2, min_names=20), H); r = L.pnl(P, T)[S0:]; g = L.stat(L.pnl(P, T, k=0)[S0:])["sr"]; R[f"{k} H{H}"] = r; show(f"{k} H{H} g{g:5.2f}", r, 365, "coin_dns_gh")
D = pd.DataFrame(R); D.to_parquet(ME / "out/coin3.parquet"); B = pd.concat([D, -D.add_prefix("inv ")], axis=1); x, nm = roll_pick(D, 2022, 365); show("rolling pick", x, 365); print(nm)
