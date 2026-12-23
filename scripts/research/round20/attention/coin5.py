"""Coins: breakouts and winners people are looking up (the rule that held on US stocks and IDX). Attention = Wikipedia views (about 40 coins) or DNS traffic of the project (about 190, two days late)."""
from lib2 import *
from coin1 import feats, panelise, V, P, L, idx
S0 = "2020-09-01"; c = P.c; u = P.uni(250, 1e6); F = panelise(feats(V)); W = {k: F[k].where(u).rank(axis=1, pct=True) for k in ("a3", "a28", "yoy")}
um = pd.read_csv(ME / "data/umb_coin_map.csv").groupby("id").b.agg(list).to_dict(); a = pd.read_parquet(ME / "data/umb_coin.parquet"); cal = pd.date_range("2017-01-01", idx[-1]); x = a.pivot_table(index="d", columns="b", values="s", aggfunc="sum").reindex(cal).fillna(0)
U = pd.DataFrame({s: x[[b for b in bs if b in x]].sum(axis=1) for s, bs in um.items() if any(b in x for b in bs)}); m = lambda n, s=0: U.shift(s).rolling(n, min_periods=int(.6 * n)).mean(); act = (U > 0).rolling(91, min_periods=40).sum() >= 30
for k, z in (("dns7", np.log((m(7) + .3) / (m(28, 7) + .3))), ("dns28", np.log((m(28) + .3) / (m(91, 28) + .3)))): z = z.where(act).shift(2).reindex(idx); z.index = P.idx; W[k] = z.reindex(columns=P.cols).where(u).rank(axis=1, pct=True)
hi = {n: c >= c.rolling(n, min_periods=n).max() for n in (20, 50)}; r28 = c.pct_change(28, fill_method=None).where(u); btc = c["binance:BTCUSDT"]; bull = btc > btc.rolling(100).mean(); lr = np.log(c.where(c > 0)).diff(); sd = lr.rolling(30).std().shift(1); EV = {"new20": hi[20], "new50": hi[50], "bigup": lr > 2.5 * sd, "win28": r28.rank(axis=1, pct=True) > .8}
def book(M, H, rg, cap=.1):
    w = (M & u).astype(float).rolling(H, min_periods=1).max(); w = w.div(w.sum(axis=1).clip(lower=1 / cap), axis=0); w = w.mul(bull.astype(float), axis=0) if rg else w; return L.pnl(P, w)[S0:]
rng = np.random.default_rng(0); rows = []
for ev, M in EV.items():
    for src in ("a3", "a28", "yoy", "dns7", "dns28"):
        ok = W[src].notna()
        for H in (3, 7, 14):
            for rg in (0, 1):
                hi_, lo_, al = (book(M & q, H, rg) for q in (W[src] > .67, W[src] < .33, ok)); log("coin_break_att", f"{ev} {src} H{H} reg{rg} high", hi_, 365); log("coin_break_att", f"{ev} {src} H{H} reg{rg} low", lo_, 365); rows.append((ev, src, H, rg, *(st(q, 365)["sr"] for q in (hi_, lo_, al)), st(hi_, 365)["cagr"], yrs(hi_)))
d = pd.DataFrame(rows, columns="ev src H rg high low any cagr years".split()); g = lambda k: d.groupby(k)[["high", "low", "any"]].mean().round(2); print(g("src").to_string()); print(g("ev").to_string()); print(d.sort_values("high", ascending=False).head(5).round(2).to_string())
