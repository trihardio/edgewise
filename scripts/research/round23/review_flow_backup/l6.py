"""Claim 1 attacks on the repaired table: histories Bybit deleted, one day late, gain by coin, shuffles, random coin lists."""
import io, contextlib, sys
from base import *
import l1; from l1 import two; binance = lambda v=None: l1.binance(None if v is None else pd.DataFrame(np.asarray(v, float)))
z = np.load(D.parents[1] / "round22/review_coin_books_2/data/w.npz"); bad = z["bad"]; l1.Gx = z["Gx"].astype(float); S1 = days.get_loc(pd.Timestamp("2023-11-01"))
raw = pd.DataFrame(np.load(D / "data/y_fixed.npy"), days, C).where(lambda v: v > 0); Y = np.log(raw).shift(1); c = pd.DataFrame(l1.c.to_numpy(), days, C); m = pd.DataFrame(M & CAN, days, C); B3 = (.0005, .001, .002)
def runs(W): w = ban(W, bad); return {b: account(w, b, s0=S1) for b in B3}
def g(o, x, a, z=None): return pd.concat([x[b][a:z] * o[b][a:z].std() / x[b][a:z].std() - o[b][a:z] for b in B3], axis=1).mean(axis=1)
O = runs(two(binance())); show = lambda nm, W: print(f"{nm:50s}", " ".join(f"{a[2:7]}:{100 * 365 * (e := g(O, x, a)).mean():+.1f}(t{e.mean() / e.std() * len(e) ** .5:.1f})" for x in [runs(W)] for a in ("2023-11-01", "2024-07-01", "2025-07-01")), flush=True)
N = two(binance(Y)); show("repaired", N)
inst = __import__("json").loads((D / "data/bybit_inst_now.json").read_text()); norm = lambda s: re.sub(r"^1(?:0+|M)(?=[A-Z0-9])|(?<=[A-Z])10+$", "", s.replace("USDT", "")); lost = pd.DataFrame(False, days, C); by = {}
for s, v in inst.items(): by.setdefault(norm(s), []).extend(v)
for q in C:
    for st, _, a, e in by.get(norm(q), []):
        if st == "Closed" and e > a: lost.loc[(days >= pd.Timestamp(a, unit="ms")) & (days < pd.Timestamp(e, unit="ms")), q] = True
lost["FETUSDT"] = days < pd.Timestamp("2026-06-01"); lost &= Y.isna() & m; print("member days on Bybit then, history gone now", int(lost["2023-11-01":].sum().sum()), "of", int((Y.isna() & m)["2023-11-01":].sum().sum()), "without a value;", lost["2023-11-01":].sum().nlargest(12).to_dict())
Yl = Y.where(~lost, c); show("deleted histories read as Binance's ratio", two(binance(Yl)))
show("Bybit read one day late", two(binance(Y.shift(1))))
w0, w1 = (ban(w, bad) for w in (two(binance()), N)); r0, r1 = (account(w, .001, s0=S1, detail=True) for w in (w0, w1)); k_ = r0[0]["2025-07-01":].std() / r1[0]["2025-07-01":].std(); i = days >= pd.Timestamp("2025-07-01")
d = pd.Series((r1[3] * k_ - r0[3])[i].sum(0) * 100, C).sort_values(); print("gain since July 2025, points", round(d.sum(), 1), "best coins", d.tail(8).round(1).to_dict(), "worst", d.head(6).round(1).to_dict())
off = pd.Series([bool((Y[q].isna() & m[q])["2025-07-01":].mean() > .5 * m[q]["2025-07-01":].mean()) if m[q]["2025-07-01":].any() else False for q in C], C); print("from coins mostly without a Bybit value", round(d[off].sum(), 1), "from the rest", round(d[~off].sum(), 1), "without the 5 best coins", round(d.iloc[:-5].sum(), 1))
rng = np.random.default_rng(7); out, lists = [], []; has = Y.notna()
for q in range(24):
    p = rng.permutation(k); v = Y.to_numpy()[:, p]; med = np.nanmedian(np.where(m & has, Y, np.nan), 1, keepdims=True); v = pd.DataFrame(np.where(has, np.where(np.isfinite(v), v, med), np.nan), days, C); x = runs(two(binance(v))); out.append([100 * 365 * g(O, x, a).mean() for a in ("2023-11-01", "2024-07-01", "2025-07-01")])
    h = has.to_numpy()[:, p] | ~m.to_numpy() if False else None
    miss_c = [j for j in range(k) if (m.iloc[:, j] & ~has.iloc[:, j]).to_numpy()[S1:].any()]; H = has.copy(); H.iloc[:, miss_c] = True    # a random list: the same coins' gap calendars on other coins
    other = rng.choice([j for j in range(k) if m.iloc[S1:, j].any()], len(miss_c), replace=False)
    for a, b in zip(miss_c, other): n_ = int((m.iloc[S1:, a] & ~has.iloc[S1:, a]).sum()); f = np.flatnonzero(m.iloc[S1:, b].to_numpy())[-n_:] + S1; H.iloc[f, b] = False
    x = runs(two(binance(c.where(H)))); lists.append([100 * 365 * g(O, x, a).mean() for a in ("2023-11-01", "2024-07-01", "2025-07-01")])
    if q % 8 == 7: print(q + 1, "shuffles of Bybit's values: median", np.median(out, 0).round(1), "max", np.max(out, 0).round(1), "all", np.sort(np.array(out)[:, 1]).round(1), "\n   random coin lists of the same size: median", np.median(lists, 0).round(1), "max", np.max(lists, 0).round(1), flush=True)
