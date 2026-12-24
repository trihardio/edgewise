"""Alt-coin options on Deribit (real prints): is their volatility dear, and does selling or buying weekly straddles pay after the prints' own spread?"""
from base import *
x = pd.concat([pd.read_parquet(f) for f in sorted((D / "opt").glob("*.parquet"))]); s = x.ins.str.extract(r"^(\w+)_USDC-(\d{1,2}[A-Z]{3}\d{2})-([\dd.]+)-([CP])$"); x["coin"], x["cp"] = s[0], s[3]; x[["px", "mark", "index", "iv", "amt"]] = x[["px", "mark", "index", "iv", "amt"]].astype(float); x["K"] = pd.to_numeric(s[2].str.replace("d", "."), errors="coerce")
x["exp"] = pd.to_datetime(s[1], format="%d%b%y", errors="coerce") + pd.Timedelta(hours=8); x["ts"] = pd.to_datetime(x.t, unit="ms"); x = x.dropna(subset=["coin", "K", "exp"]); x = x[x["index"] > 0]
x["days"] = (x.exp - x.ts).dt.total_seconds() / 86400; x["m"] = np.log(x.K / x["index"]); x["day"] = x.ts.dt.normalize()
print("trades per coin and year\n", x.groupby([x.coin, x.ts.dt.year]).size().unstack().fillna(0).astype(int).to_string())
print("print against mark, % of mark, options over 0.5% of spot:", x[x.mark / x["index"] > .005].assign(e=lambda d: np.where(d.side == "buy", d.px / d.mark - 1, 1 - d.px / d.mark) * 100).groupby("coin").e.median().round(2).to_dict())
ref = x.sort_values("ts")[["ts", "coin", "index"]]
def settle(c, e):
    q = SE.get((c, e))
    return q
E_ = x[["coin", "exp"]].drop_duplicates().sort_values("exp"); E_["ts"] = E_.exp; z = pd.merge_asof(E_.astype({"ts": "datetime64[ns]"}), ref.astype({"ts": "datetime64[ns]"}).sort_values("ts"), on="ts", by="coin", direction="nearest", tolerance=pd.Timedelta(hours=6)); SE = {(a, b): c for a, b, c in zip(z.coin, z.exp, z["index"])}
rows = []
for (c, e), g in x[(x.days > 0)].groupby(["coin", "exp"]):
    S1 = SE.get((c, e), np.nan)
    if not S1 > 0: continue
    for nd in (7, 14, 28):                                              # entry window: 24 hours that begin nd+0.3 days before expiry
        w = g[(g.days <= nd + .35) & (g.days > nd - .65)]
        if len(w) < 4: continue
        S0 = w["index"].median(); ks = w.groupby("K").cp.nunique(); ks = ks[ks == 2].index
        if not len(ks): continue
        K = min(ks, key=lambda k: abs(np.log(k / S0)))
        if abs(np.log(K / S0)) > .06: continue
        L_ = {}
        for cp in "CP":
            q = w[(w.K == K) & (w.cp == cp)]; mk = q.mark.median(); L_[cp] = (q[q.side == "sell"].px.median() if (q.side == "sell").any() else mk * .96, q[q.side == "buy"].px.median() if (q.side == "buy").any() else mk * 1.04, mk)
        pay = abs(S1 - K); fee = 2 * min(.0003 * S0, .125 * (L_["C"][2] + L_["P"][2]) / 2)
        rows.append((c, e, nd, S0, K, w.iv.median(), sum(L_[a][0] for a in "CP") / S0, sum(L_[a][1] for a in "CP") / S0, sum(L_[a][2] for a in "CP") / S0, pay / S0, fee / S0))
t = pd.DataFrame(rows, columns="coin exp nd S0 K iv bid ask mark pay fee".split()); t["short"] = t.bid - t.pay - t.fee; t["long"] = t.pay - t.ask - t.fee; t["short_mark"] = t.mark - t.pay; t.to_parquet(D / "straddles.parquet")
g = t.groupby(["nd", "coin"]); print((g[["mark", "pay", "short_mark", "short", "long"]].mean() * 100).round(2).assign(n=g.size(), t_short=(g.short.mean() / g.short.std() * g.size() ** .5).round(1)).to_string())
print((t.groupby(["nd", t.exp.dt.year])[["short_mark", "short", "long"]].mean() * 100).round(2).to_string())
