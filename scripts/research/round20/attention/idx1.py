"""IDX: Indonesian and English Wikipedia views of each listed company (used the next session: 19:00 UTC labels are out by 23:40 UTC, IDX opens 02:00 UTC). Long only market, so: top and bottom fifth against all."""
from lib2 import *
D = RES / "round19/idx52w/data/np"; ld = lambda k: np.load(D / f"{k}.npy", allow_pickle=True); idx = pd.DatetimeIndex(ld("P_idx")).tz_localize(None).normalize(); cols = [str(c).split(":")[-1] for c in ld("F_cols")]; Cf, OO, C, RW, val, U = (ld(k) for k in ("P_Cf", "P_O", "P_C", "P_R", "F_val", "F_U")); T, N = Cf.shape
print(idx[0], idx[-1], N, "O/C median", np.nanmedian(OO[-500:] / Cf[-500:]), "raw/adj", np.nanmedian(RW[-500:] / Cf[-500:]), cols[:4])
cal = pd.date_range("2015-05-02", idx[-1]); V = pd.DataFrame(0., cal, cols)
for p in ("wiki_idx_id", "wiki_idx_en"):
    for f in (ME / "data" / p).glob("*.parquet"): x = pd.read_parquet(f).pivot_table(index="d", columns="id", values="h", aggfunc="sum"); x.index = pd.to_datetime(x.index); V = V.add(x.reindex(index=cal, columns=cols).fillna(0), fill_value=0)
V = V[cols]; m28 = V.rolling(28).mean(); print("tickers with 3+ views a day by year", (m28 >= 3).groupby(cal.year).last().sum(axis=1).to_dict(), "10+", (m28 >= 10).groupby(cal.year).last().sum(axis=1).to_dict())
O2 = pd.DataFrame(np.where(OO > 0, OO, Cf), idx, cols); r = (O2.shift(-1) / O2 - 1).clip(-.5, 1).fillna(0).to_numpy(); lr = np.log(pd.DataFrame(Cf, idx, cols)).diff().fillna(0); val = pd.DataFrame(val, idx, cols); u = pd.DataFrame(U.astype(bool), idx, cols) & (val.rolling(20).median() > 2e9)
wk8 = sum(V.shift(7 * i) for i in range(1, 9)) / 8; v3, v7 = V.rolling(3).sum(), V.rolling(7).sum(); F = {"a1": np.log((V + 3) / (wk8 + 3)), "a3": np.log((v3 + 6) / (sum(v3.shift(7 * i) for i in range(1, 9)) / 8 + 6)), "a7": np.log((v7 + 12) / (V.rolling(56).sum().shift(7) / 8 + 12)), "a28": np.log((m28 + 2) / (V.rolling(84).mean().shift(28) + 2)), "yoy28": np.log((m28 + 2) / (m28.shift(364) + 2)), "lvl": np.log(m28 + 1)}
pos = cal.searchsorted(idx, side="right") - 1; ok = pos >= 0                      # row t (after the close of session t): views labelled up to t 19:00 UTC, out before the next open
live = (m28 >= 3); G = {}
for k, x in F.items(): y = pd.DataFrame(np.nan, idx, cols); y[ok] = x.where(live).to_numpy()[pos[ok]]; G[k] = y.where(u)
r5, r21, r126 = (lr.rolling(n).sum() for n in (5, 21, 126)); lv = np.log(val.rolling(20).mean() + 1); rv = np.log((val.rolling(3).mean() + 1) / (val.rolling(60).mean() + 1))
for k in ("a1", "a3", "a7", "a28", "yoy28"): G[k + "_res"] = resid(G[k], [lr, r5, r21, lr.abs(), r5.abs(), rv, r126])
G["lvl_res"] = resid(G["lvl"], [lv, r126]); a, h = idx.searchsorted(pd.Timestamp("2016-07-01")), idx.searchsorted(pd.Timestamp("2021-07-01")); n = G["a7"].notna().sum(axis=1); print("names", n.groupby(idx.year).mean().round().to_dict())
def port(s, H): w = s.astype(float); w = w.div(w.sum(axis=1).clip(lower=1), axis=0); W = w.rolling(H).mean().shift(1).fillna(0).to_numpy(); return (W * r).sum(1), np.abs(np.diff(W, axis=0, prepend=0)).sum(1)
s_ = lambda d: f"{245e2 * d.mean():+6.1f}({d.mean() / d.std() * len(d) ** .5:+4.1f})"
for k, x in G.items():
    q = x.rank(axis=1, pct=True)
    for H in (1, 5, 21, 63):
        (t, to), (b, _), (m, _) = port(q > .8, H), port(q <= .2, H), port(q.notna(), H); net = pd.Series(t - .0070 * to / 2 * 1.0, idx)[a:-1]; log("idx_wiki", f"{k} H{H} top fifth", net, 245); print(f"{k:9} H{H:2} top-all {s_((t - m)[a:h])} {s_((t - m)[h:-1])} | bot-all {s_((b - m)[a:h])} {s_((b - m)[h:-1])} | turn {to[a:].mean():.2f}", flush=True)
