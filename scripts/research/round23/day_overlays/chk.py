"""Attacks on Few Auction Picks: random names of the same day and same ATR tenth, or the same day and same gap tenth; real auctions; rolling choice over all 120 versions of the grid; liquidity; days late in the sample."""
from auc6 import *
RVP = H.parents[1] / "round22/review_ndx_stocks_in_play/data/p.parquet"; p = pq.read_table(RVP, columns=["sym", "d", "oc", "sday", "atr", "raw", "gap", "nq", "adv"], filters=[("adv", ">=", 5e7), ("d", ">=", pd.Timestamp("2015-01-01"))]).to_pandas(); p = p[p.nq & (p.raw >= 5)]; p["e"] = p.oc - p.sday; p["d"] = p.d.astype("datetime64[us]"); p["ga"] = p.gap / p.atr; p = p.dropna(subset=["e", "atr", "ga"]).reset_index(drop=True)
for c in ("atr", "ga"): p["q" + c] = (p.groupby("d")[c].rank(pct=True) * 10).clip(upper=9.999).astype(int)
x = P[(P.src == "own1") & (P.d >= "2015")].copy(); w = wall(x); x["w"] = w; x = x[x.w > 0]; x["d"] = x.d.astype("datetime64[us]"); days = pd.DatetimeIndex(ALL[ALL >= "2015"]).astype("datetime64[us]"); x = x.merge(p[["d", "sym", "qatr", "qga"]], on=["d", "sym"], how="left"); print("picks", len(x), "placed", x.qatr.notna().mean().round(3)); x = x[x.qatr.notna()]
base = account(x, x.w.to_numpy(), days, 37_000.); print("the book, matched picks: gross bp a day", round(base.g.mean() * 1e4, 2), "net", round(base.ret.mean() * 1e4, 2))
for c in ("qatr", "qga"):
    g = p.groupby(["d", c]).indices; ev = p.e.to_numpy(); idx = [g[k] for k in zip(x.d, x[c].astype(int))]; rng = np.random.default_rng(3); res = []
    n = np.array([len(i) for i in idx]); st_ = np.r_[0, np.cumsum(n)[:-1]]; flat = np.concatenate(idx)
    for _ in range(200): r = ev[flat[st_ + (rng.random(len(n)) * n).astype(int)]]; res.append((x.w * x.side * r).sum() / len(days) * 1e4)
    print(f"random names, same day and {c}: gross bp a day mean {np.mean(res):.2f} most {np.max(res):.2f} (book {base.g.mean() * 1e4:.2f}), as good {np.sum(np.array(res) >= base.g.mean() * 1e4)} of 200", flush=True)
# rolling choice over the whole grid of auc3 (draw 1)
S = pd.read_parquet(D / "auc3.parquet"); k1 = [c for c in S if c.endswith("|1")]; R1, R2 = S[k1], S[[c[:-1] + "2" for c in k1]]; R2.columns = R1.columns; z, z2, pk = [], [], []
for y in range(2017, 2027): h = (R1[:str(y - 1)] + R2[:str(y - 1)]) / 2; top = h.apply(sh).nlargest(20).index; z.append(R1.loc[str(y), top].mean(axis=1)); z2.append(R2.loc[str(y), top].mean(axis=1)); pk.append(f"{y}: " + ", ".join(sorted(set(t.split()[0] + ">" + t.split()[2] for t in top))[:6]))
z, z2 = pd.concat(z), pd.concat(z2); print("each January the 20 best of 120 (Sharpe at 1.5x costs, earlier years), held together: ", st(z, "2017"), "2x", st(z2, "2017"), "since 2022", st(z, "2022"), yrs(z)); print("\n".join(pk)); al = R1.mean(axis=1)["2017":]; print("all 120 held together", st(al, "2017"), "2x", st(R2.mean(axis=1), "2017"))
# real auctions
q = pd.read_parquet(H.parents[1] / "round22/review_ndx_stocks_in_play/data/tick.parquet"); sc = q.r.where((q.r - 1).abs() > .03, 1.); q["fr"] = (q.ax / sc / q.o).fillna(1); q["d"] = q.d.astype("datetime64[us]"); o = []
for i in range(5):
    y = P[P.src == f"own{i}"].copy(); y["w"] = wall(y); y = y[y.w > 0]; y["d"] = y.d.astype("datetime64[us]"); y = y.merge(q[["d", "sym", "side", "fr"]], on=["d", "sym", "side"], how="left"); y = y[y.d.isin(q.d.unique())]; y["r"] = y.side * ((1 + y.oc) / y.fr.fillna(1) - 1 - y.sday); y["cov"] = y.fr.notna(); o.append((y.w * (y.r - .001)).groupby(y.d).sum().reindex(sorted(q.d.unique())).fillna(0)); C_ = y
o = pd.concat(o, axis=1).mean(axis=1) * 1e4; print(f"real auctions, 150 days, net of 10 bps a round trip: {o.mean():.1f} bp a day t {o.mean() / o.std() * len(o) ** .5:.2f}, weight with a real print {(C_.w * C_['cov']).sum() / C_.w.sum():.2f}; without its best 5 days {o.sort_values()[:-5].mean():.1f}")
r = base.ret; 
for nm, m in (("price under $10", x.raw < 10), ("$10 to 30", (x.raw >= 10) & (x.raw < 30)), ("over $30", x.raw >= 30), ("adv under 100m", x.adv < 1e8), ("adv 100 to 300m", (x.adv >= 1e8) & (x.adv < 3e8)), ("adv over 300m", x.adv >= 3e8), ("ATR over 15%", x.atr > .15), ("ATR under 15%", x.atr <= .15), ("shorts", x.side < 0), ("longs", x.side > 0)): a = account(x[m], x.w[m].to_numpy(), days, 37_000.); print(f"{nm}: share of weight {x.w[m].sum() / x.w.sum():.2f}, net bp a day {a.ret.mean() * 1e4:.2f}, Sharpe {sh(a.ret):.2f}, since 2022 {sh(a.ret['2022':]):.2f}")
