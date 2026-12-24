"""Big Money Lean only on coins that OKX itself trades that day (dead coins included: OKX's funding archive, first to last stamp; its live ratios after 25 November 2026).
Is the filter real? Other filters (Bybit, Gate, MEXC, KuCoin, Hyperliquid, a year of age), random filters of the same size, choice from the past, coins outside, later fills, costs."""
from p3lib import *
import re
r, f, can = rl.returns(); days = rl.days; ix = days + pd.Timedelta(days=1); s1 = len(days) - 2; s0 = int(np.searchsorted(days, pd.Timestamp("2024-04-01"))); rng = np.random.default_rng(9); first = pd.Timestamp("2025-01-01")
rl.Z = {k: rl.Z[k] for k in rl.Z.files if k[:2] in ("B_", "G_")} | {f"X_{k}": v for k, v in okx(rl.C, days).items()}; F = {e: rl.facts(e, rl.M) for e in "BGX"}; sh = [re.sub(r"^1(?:000)+", "", c[:-4]) for c in rl.C]
CD = H.parents[1] / "round20/carry/data"; n = len(days); LATE = (days > pd.Timestamp("2026-11-25"))[:, None]
L = np.zeros(rl.M.shape, bool)
for j, c in enumerate(sh):
    p = CD / f"okx_fund/{c}.parquet"
    if p.exists(): t = pd.to_datetime(pd.read_parquet(p, columns=["funding_time"]).funding_time, unit="ms"); L[:, j] = (days >= t.min().ceil("D")) & (days < t.max().floor("D"))      # from the first full day to the day before the last
L = (L & ~LATE) | np.isfinite(rl.Z["X_ttp"])


def listed(px):
    """A price that day on another venue, from a wide table or a folder of daily files."""
    if isinstance(px, str): x = pd.read_parquet(CD / px); x.index = x.index.tz_localize(None); x = x.reindex(index=days, columns=sh)
    else: x = pd.DataFrame({c: (lambda y: pd.Series(y.c.to_numpy(), pd.to_datetime(y.t, unit="s")))(pd.read_parquet(px / f"{c}.parquet")) for c in dict.fromkeys(sh) if (px / f"{c}.parquet").exists()}).reindex(index=days, columns=sh)
    return x.notna().to_numpy()


age = np.cumsum(np.isfinite(pd.DataFrame(rl.O, rl.grid).reindex(days).to_numpy()), 0) >= 365
FIL = {"OKX": L, "Bybit": listed("p_by_c.parquet"), "Hyperliquid": listed("p_hl_c.parquet"), "MEXC": listed(H / "data/px_mexc"), "KuCoin": listed(H / "data/px_kucoin"), "a year on Binance": age}
net = lambda W, c=.0015: pd.Series(rl.pnl(W, r, f, c)[0], ix)[s0:s1]


def go(sig, both_=True):
    sig = {k: rl.rk(v) for k, v in sig.items()}
    if both_: W, _ = both(sig, r, f, can, s0, s1, ix, first="2025-01-01"); return W
    av = np.zeros(r.shape, "float32"); books(sig, r, f, can, s0, each=lambda i, w: av.__iadd__(w / len(VERS))); return {"avg": av}


rr = lambda s, m: {k: rl.rk(np.where(m, sum(np.nan_to_num(F[e][k], nan=np.nan) for e in s), np.nan)) for k in F["B"]}
BG = {k: F["B"][k] + F["G"][k] for k in F["B"]}; cut = lambda s, m: {k: np.where(m, v, np.nan) for k, v in s.items()}
base = go(BG); b = net(base["avg"]); bc = net(base["chain"])[first:]; out = {"BG|none": base}
print("member days inside each filter", {k: round(float((rl.M & v)[s0:s1].sum() / rl.M[s0:s1].sum()), 2) for k, v in FIL.items()}); print("paper book, no filter          average", sm(b), "| <Oct25", rl.stat(b[:"2025-09"])["cagr"], "| chain", sm(bc))
for k, m in FIL.items():
    W = go(cut(BG, m)); a, c = net(W["avg"]), net(W["chain"])[first:]; o = net(go(cut(BG, ~m), False)["avg"]) if (rl.M & ~m)[s0:s1].sum(1).mean() > 22 else None; w = (a * (b.std() / a.std()) - b).resample("W").sum()
    print(f"only coins on {k:18s} average", sm(a), "| <Oct25", rl.stat(a[:"2025-09"])["cagr"], "| chain", sm(c), "| equal risk less no filter: t", round(float(w.mean() / w.std() * len(w) ** .5), 2), "| the coins outside:", sm(o) if o is not None else "too few", flush=True)
    if k == "OKX": out["BG|OKX"] = W; own = rl.stat(a)["sharpe"]
sz = (rl.M & L)[s0:s1].sum() / rl.M[s0:s1].sum(); nul = []                              # random filters: each coin in or out for good, the same share of member days
for _ in range(60): m = np.broadcast_to(rng.random(rl.M.shape[1]) < sz, rl.M.shape); nul.append(rl.stat(net(go(cut(BG, m), False)["avg"]))["sharpe"])
print("random filters of that size, Sharpe of the average: mean", round(np.mean(nul), 2), "95th", round(np.percentile(nul, 95), 2), "best", round(max(nul), 2), "| OKX", own, "| as good", sum(x >= own for x in nul), "of 60", flush=True)
X2 = {k: np.where(np.isfinite(F["X"][k]), F["X"][k], np.where(L, F["G"][k], np.nan)) for k in BG}                                       # a coin OKX has dropped since: its ratios are gone, Gate stands in
for nm, s in {"G|OKX": cut(F["G"], L), "B|OKX": cut(F["B"], L), "GX|OKX": {k: F["G"][k] + X2[k] for k in BG}, "BGX|OKX": {k: BG[k] + X2[k] for k in BG}, "G|none": F["G"], "B|none": F["B"]}.items():
    out[nm] = go(s); print(f"{nm:10s} average", sm(net(out[nm]["avg"])), "| <Oct25", rl.stat(net(out[nm]["avg"])[:"2025-09"])["cagr"], "| chain", sm(net(out[nm]["chain"])[first:]), flush=True)
A = pd.DataFrame({k: net(v["avg"]) for k, v in out.items()}); ch, pick = [], []
for a in [t for t in pd.date_range(first, A.index[-1], freq="MS") if t.month in (1, 7)]:
    p = A[A.index < a - pd.Timedelta(days=1)]; k = (p.mean() / p.std()).idxmax(); pick.append(k); ch.append(A.loc[(A.index >= a) & (A.index < a + pd.DateOffset(months=6)), k])
ch = pd.concat(ch); print("venues and filter chosen from the past:", pick, sm(ch)); ch.rename("ret").rename_axis("date").to_csv(H / "returns_lean_okx_listed.csv")
for k in ("BG|OKX", "GX|OKX", "G|OKX"):
    print(k, "chain at 2x costs", sm(net(out[k]["chain"], .003)[first:]), "| average at 2x", sm(net(out[k]["avg"], .003)), "| coins", tops(out[k]["avg"][s0:s1], r[s0:s1], f[s0:s1]))
r2, f2, _ = rl.returns(lag=2)
for k in ("BG|OKX", "GX|OKX"): print(k, "a day late, average", sm(pd.Series(rl.pnl(out[k]["avg"], r2, f2, .0015)[0], ix)[s0:s1]))
np.savez_compressed(H / "data/p3_listed.npz", L=L, **{k: v["avg"] for k, v in out.items()}); A.to_parquet(H / "data/p3_listed.parquet")
