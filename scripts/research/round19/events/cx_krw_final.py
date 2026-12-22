"""Luck checks, stress tests, size, December 2026 and the frozen files for the new-venue listing fade."""
from cx_krw import *
import json, glob
E = paths(); ch = {}; S = {k: book(E, VS[k[0]], *k[1:])[0] for k in grid}
for y in range(2022, 2028): ch[y] = max(S, key=lambda k: S[k][S[k].index.year < y].mean() / (S[k][S[k].index.year < y].std() + 1e-9))
def chain(EE, **k): return pd.concat([book(EE, VS[ch[y][0]], *ch[y][1:], **k)[0].loc[str(y)] for y in range(2022, 2027)])
c = chain(E); print("pick 2027", ch[2027]); print("CHAIN", st(c)); print("without 2025", st(c[c.index.year != 2025])["cagr"], "| size 20%", st(chain(E, size=.2)), "| 2x cost", st(chain(E, cost=2))["cagr"], "| 4x cost", st(chain(E, cost=4))["cagr"])
T = [x for y in range(2022, 2027) for x in book(E, VS[ch[y][0]], *ch[y][1:])[1] if x[0].year == y]; r = np.array([x[3] for x in T]); wk = pd.Series(r).groupby([str(x[0])[:7] for x in T]).mean(); print(len(r), "trades mean %.1f%% median %.1f%% win %.0f%% worst %.0f%% best %.0f%% t by month %.1f" % (r.mean() * 100, np.median(r) * 100, (r > 0).mean() * 100, r.min() * 100, r.max() * 100, wk.mean() / wk.std() * len(wk) ** .5)); print("by venue", pd.DataFrame(T).groupby(2)[3].agg(["count", "mean", "median"]).round(3).to_csv(sep=" "))
s = np.sort(r); print("without the 10 best trades: mean %.1f%%" % (s[:-10].mean() * 100)); print("best 20 versions of each earlier period averaged:", st(pd.concat([sum(S[k] for k in sorted(S, key=lambda k: -S[k][S[k].index.year < y].mean() / (S[k][S[k].index.year < y].std() + 1e-9))[:20]).loc[str(y)] / 20 for y in range(2022, 2027)])))
# late entry
def later(e, h): z = dict(e); z["o"], z["h"], z["f"], z["i"] = e["o"][h:] / e["o"][h], e["h"][h:] / e["o"][h], e["f"][h:], e["i"] + h; return z
for h in (6, 24, 72): print(f"entered {h} h later", st(chain([later(e, h) for e in E if len(e["o"]) > h + 2]))["cagr"], end=" | ")
print()
# same coins on random other days
rng = np.random.default_rng(11); B = {}; own = {}; [own.setdefault(e["sym"], []).append(e["i"]) for e in E]
for s_ in own:
    b = panel.load(s_, "1h", "binance"); a = np.full(len(t), np.nan, "float32"); hh = a.copy(); q = b.index.intersection(t); ix_ = t.get_indexer(q); a[ix_] = b.open.reindex(q).values; hh[ix_] = b.high.reindex(q).values; f = P / f"binance/funding/{s_}.parquet"; fu = np.zeros(len(t), "float32")
    if f.exists(): z = pd.read_parquet(f).rate; z.index = z.index.floor("h"); fu = z.groupby(level=0).sum().reindex(t).fillna(0).values.astype("float32")
    B[s_] = (a, hh, fu, ix_[0] + 21 * 24, ix_[-1] - K - 1)
def fake():
    out = []
    for e in E:
        a, hh, fu, lo, hi = B[e["sym"]]; y = t[e["i"]].year; ok = [i for i in range((max(lo, 72) // 24 + 1) * 24, hi, 24) if all(abs(i - o) > 720 for o in own[e["sym"]])]
        near = [i for i in ok if abs(i - e["i"]) < 24 * 270] or ok                   # keep the era: within nine months of the real event where possible
        if not near: continue
        i = near[rng.integers(len(near))]; o = pd.Series(a[i:i + K + 1]).ffill().values
        if np.isfinite(o[0]) and o[0] > 0: out.append(dict(venue=e["venue"], sym=e["sym"], i=i, pre=0., o=o / o[0], h=pd.Series(hh[i:i + K + 1]).ffill().values / o[0], f=fu[i:i + K + 1]))
    return out
Z = [st(chain(fake())) for _ in range(60)]; cg = np.array([z["cagr"] for z in Z]); print("same coins on random days, 60 books: median %.1f%%, 95th %.1f%%, best %.1f%%, sharpe median %.2f best %.2f" % (np.median(cg), np.percentile(cg, 95), cg.max(), np.median([z["sh"] for z in Z]), max(z["sh"] for z in Z)))
c.index = c.index.tz_localize(None); c.rename("ret").rename_axis("date").to_csv(H / "returns_venue_listing_fade.csv", float_format="%.6f")
for f in ("shorts/returns_listing_short.csv", "shorts/returns_listing_plus_unlock.csv", "flowbook/returns_flow_v2.csv"): b = pd.read_csv(H.parent / f, index_col=0).iloc[:, 0]; b.index = pd.to_datetime(b.index, utc=True).tz_localize(None).normalize(); j = pd.concat([c.rename("a"), b[~b.index.duplicated()]], axis=1, join="inner").dropna(); print(f, "corr", round(float(j.corr().iloc[0, 1]), 2))
v = pd.read_csv(H / "data/venue_first.csv", parse_dates=["first"]); v = v[v["first"] >= "2026-11-29"]; res = []
for x in v.itertuples():
    f = H.parent / f"rescue_crypto/data/dec/{x.coin}USDT.json"; d = x.first.tz_localize("UTC").normalize() + pd.Timedelta(days=2 if x.venue == "bithumb" else 1)
    if not f.exists(): continue
    b = pd.DataFrame(json.load(open(f))).iloc[:, [0, 1]].astype(float); o = pd.Series(b[1].values, index=pd.to_datetime(b[0].astype("int64"), unit="ms", utc=True)); 
    if (d - o.index[0]).days >= 21 and o.index[-1] > d + pd.Timedelta("1D") and d in o.index: res.append((x.venue, x.coin, str(d)[:10], round(float(o.iloc[-1] / o[d] - 1) * 100, 1), str(o.index[-1])[:10]))
print("December entries, coin move to the last bar:", res)
