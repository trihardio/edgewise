"""Two keys: legs, difference test, rolling choice of the gate, December, and SOL options as a market nobody tuned on."""
import op4
from op4 import *
F1 = pd.read_parquet(DD / "facts_one.parquet"); op4.F = F1; one = lambda w=730, fs=("corr30", "corrz", "corr90"): op4.state(list(fs), w); ONE = one()
def legs(sig):
    o = {}
    for side in ("buy", "sell"):
        t = 0
        for c in ("BTC", "ETH"):
            fr, ix, dv = U[c]; g = sig.reindex(ix).to_numpy()[fr] if sig is not None else np.full(len(fr), np.nan); r1 = (lambda p: np.clip(2 * (.75 - p), 0, 1)) if side == "buy" else (lambda p: np.clip(2 * (p - .25), 0, 1)); w = np.nan_to_num(r1(dv[fr])); w = np.minimum(w, np.where(np.isfinite(g), r1(g), 1)); t = t + pd.Series(w @ U[1., c, side], ix)
        o[side] = t["2021":"2026-12-21"]
    return o
b0, b1 = book(None), book(ONE); log("opt2key", "round 19 book to 21 Dec", b0); log("opt2key", "two keys to 21 Dec", b1); log("opt2key", "two keys 2x costs to 21 Dec", book(ONE, 2.))
for s in ("buy", "sell"): log("opt2key", f"leg {s}, one key", legs(None)[s], False); log("opt2key", f"leg {s}, two keys", legs(ONE)[s], False)
k = b0.std() / b1.std(); log("opt2key", f"two keys at the old book's risk (x{k:.2f})", b1 * k); d = b1 * k - b0; rng = np.random.default_rng(3); n = len(d); L = 30; v0, v1 = b0.to_numpy(), b1.to_numpy(); o = []
for _ in range(4000): i = (rng.integers(0, n, n // L + 1)[:, None] + np.arange(L)).ravel()[:n] % n; a, b = v0[i], v1[i]; o.append(b.mean() / b.std() * 365 ** .5 - a.mean() / a.std() * 365 ** .5)
print(f"Sharpe gain {np.mean(o):.2f}, 5% to 95%: {np.quantile(o, .05):.2f} to {np.quantile(o, .95):.2f}, chance it is not above zero {np.mean(np.array(o) <= 0):.3f}")
print("December 1-21: one key %.2f%%, two keys %.2f%%" % (100 * ((1 + b0["2026-12"]).prod() - 1), 100 * ((1 + b1["2026-12"]).prod() - 1)), "| gate now", ONE.dropna().tail(1).round(2).to_dict())
G_ = {(w, fs): book(one(w, fs)) for w in (365, 730, 1500) for fs in (("corr30",), ("corrz",), ("corr90",), ("corr30", "corrz", "corr90"))}; G_["none"] = b0; o = []
for y in range(2022, 2027): z = {g: stat(G_[g][:f"{y - 1}"])["sr"] for g in G_}; t = max(z, key=z.get); o.append(G_[t][str(y)]); print(y, t, end=" | ")
print(); r = pd.concat(o); log("opt2key", "gate chosen each January, 2022 on", r); log("opt2key", "  one key same years", b0["2022":]); log("opt2key", "  fixed two keys same years", b1["2022":]); fri = [(b1[y].ne(0)).mean().round(2) for y in map(str, range(2021, 2027))]; print("share of days with a position", fri)
SG["SOL"] = S.signals("SOL"); Dx = SG["SOL"]; a = Dx.p180.first_valid_index(); res = {}
import simple
for nm, wl, wh in (("one key", LOr(DV), HIr(DV)), ("two keys", lambda D: np.minimum(LOr(DV)(D), LOr(lambda q: ONE.reindex(q.index.tz_localize(None).normalize()).set_axis(q.index))(D).fillna(1)), lambda D: np.minimum(HIr(DV)(D), HIr(lambda q: ONE.reindex(q.index.tz_localize(None).normalize()).set_axis(q.index))(D).fillna(1)))):
    for cm in (1., 2.): e = sum(nrm(bk(wl, T, s, coins=("SOL",), cm=cm)) for s, T in BUY) / len(BUY) + sum(nrm(bk(wh, T, s, coins=("SOL",), cm=cm)) for s, T in SELL) / len(SELL); res[nm, cm] = e[str(a.date()):]; log("opt2key", f"SOL {nm} costs x{cm:g}", res[nm, cm])
b1.rename("ret").rename_axis("date").round(8).to_csv(cl.ME / "returns_two_key_options.csv")
