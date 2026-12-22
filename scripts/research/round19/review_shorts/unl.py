"""Own rebuild of "Unlock Jump Short" on the round 17 daily panel and the DefiLlama files."""
import json, re, glob
from eng import *
G = {x["id"]: x["symbol"].upper() for x in json.load(open(H / "data/gecko_list.json"))}
c = pd.read_parquet(P / "close.parquet").astype(float); idx = c.index
hi, lo, q, f = (pd.read_parquet(P / f"{n}.parquet").reindex(index=idx, columns=c.columns).astype(float) for n in ("high", "low", "qv", "fund"))
base = {}
for k in c:
    base.setdefault(re.sub(r"^(1000000|100000|10000|1000|1M)", "", k.split(":")[1].removesuffix("USDT")), k)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
ad = {}
for l in open(H.parent / "shorts/data/adapters.csv"):
    ts, p = l.strip().split(",", 1)
    n = norm(p.split("/")[-1].removesuffix(".ts")); ad[n] = min(int(ts), ad.get(n, 1 << 60))
S, pub, un = {}, {}, []
for p in sorted(glob.glob(str(H.parents[3] / "data/cache/defillama_emissions/*.json"))):
    e = json.load(open(p))
    if isinstance(e, list): e = e[0] if e and isinstance(e[0], dict) else {}
    g = e.get("gecko_id"); sym = G.get(g)
    k = base.get(sym) if sym else None
    if k is None: continue
    ser = [pd.Series({int(r["timestamp"]) // 86400: float(r["unlocked"]) for r in s["data"]}) for s in (e["documentedData"] or {}).get("data", []) if s["data"]]
    if not ser: continue
    s = pd.concat(ser, axis=1).sort_index(); s = s.reindex(range(s.index[0], s.index[-1] + 1)).ffill().fillna(0).sum(axis=1)
    if k in S: un.append(("dup", k, p.split("/")[-1])); continue
    S[k] = s
    slug = Path(p).stem; t = ad.get(norm(slug)) or ad.get(norm(e["name"])) or ad.get(norm(g))
    if t is None: un.append(("noadapter", k, slug))
    else: pub[k] = t // 86400 + 1
S = pd.DataFrame(S)
if __name__ == "__main__":
    print("mapped", S.shape[1], "with adapter date", len(pub), [x for x in un][:14])


def run(h=30, th=.20, age=30, minq=2e6, hedge_="alt", strict=True, slip=1., delay=0, keep=None, S=S, detail=False):
    e = np.arange(E0, E0 + len(idx))
    s0 = S.reindex(e).to_numpy(); s1 = S.reindex(e + h).to_numpy()
    with np.errstate(all="ignore"): j = np.where(s0 > 0, s1 / s0 - 1, 0)
    sig = pd.DataFrame(np.nan_to_num(j) > th, idx, S.columns)
    cc, hh, ll, qq, ff = (x[S.columns] for x in (c, hi, lo, q, f.fillna(0)))
    vol = np.sqrt(((np.log(hh / ll) / 1.665) ** 2).rolling(14, min_periods=5).mean()).shift()
    first = cc.notna().idxmax()
    for k in S.columns:
        p = H.parents[3] / "data/cache/binance_vision/spot_1h" / (k.split(":")[1] + ".parquet")
        if p.exists():
            sp = pd.read_parquet(p, columns=["close"]).index[0]; sp = sp if sp.tz else sp.tz_localize("UTC")
            first[k] = min(first[k], sp.floor("D"))
    old = pd.DataFrame({k: idx >= first[k] + pd.Timedelta(days=age) for k in S.columns}, index=idx)
    liq = qq.rolling(14, min_periods=5).median().shift() > minq
    ok = sig & old & liq & cc.shift().notna() & cc.notna()
    if strict:
        ok &= pd.DataFrame({k: e >= pub.get(k, 10**9) for k in S.columns}, index=idx)
    if keep is not None: ok &= pd.Series(S.columns.isin(keep), S.columns)
    w = (0.008 / vol.clip(lower=.04)).clip(upper=.20).where(ok, 0).fillna(0)
    w = w.rolling(3, min_periods=1).mean().shift(delay).fillna(0)
    w = w.where(cc.notna(), 0)
    w = w.div(w.sum(axis=1).clip(lower=1), axis=0)
    ret = (cc / cc.shift() - 1).fillna(0)
    cost = np.array([{"meme": .01, "alt": .001, "major": .0002}[lib.coin_class(k.split(":")[1])] + .0005 for k in S.columns]) * slip
    pnl = -w * (ret - ff.reindex_like(w))
    drift = (w * (1 + ret)).shift().fillna(0)
    tc = ((w - drift).abs() * cost)
    hd = globals()["hedge"](); hr = (hd[hedge_] - (.0015 * hd.turn if hedge_ == "alt" else 0))
    gs = w.sum(axis=1); htc = (gs - (gs * (1 + hd[hedge_])).shift().fillna(0)).abs() * .0015 * slip
    r = pnl.sum(axis=1) + gs * hr - tc.sum(axis=1) - htc
    r.index = r.index.tz_localize(None)
    return (r, w, pnl - tc + w.mul(hr, axis=0)) if detail else r


if __name__ == "__main__":
    for st in (True, False):
        r, w, pc = run(strict=st, detail=True); a = r["2022":]; wc = pc.loc["2022":].sum(); used = (w.loc["2022":] > 0).any()
        print("strict", st, stats(a), "coins", used.sum(), "won", (wc[used] > 0).sum(), "gross", round(w.loc["2022":].sum(axis=1).mean(), 3)); print(wc[used].sort_values(ascending=False).round(3).head(6).to_dict())
