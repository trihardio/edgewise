"""ETF flow drift as a trade, judged honestly. After each US session: BTC fund flow above or below its own recent habit -> long or short until the next figure. Grid, rolling choice every half year from January 2025,
the same procedure on flows moved in time (placebo), costs doubled, December 2026 as fresh days (prices fetched from Binance)."""
import json, itertools, sys, numpy as np, pandas as pd
from lib import D, H, st, yr, log, ex_best
from web import js
T = H.parents[1] / "round19/trend/data"; j = json.load(open(D / "etf_flows_20261223_0354utc.json")); F = pd.DataFrame(j); F["day"] = pd.to_datetime(F.day).dt.tz_localize(None).astype("datetime64[ns]"); f = F[F.gecko_id == "bitcoin"].set_index("day").total_flow_usd / 1e6
C = ["btc", "eth", "sol"]; c = [f"binance:{k.upper()}USDT" for k in C]; o, fu = (pd.read_parquet(T / f"p4_{n}.parquet", columns=c).astype(float).set_axis(C, axis=1)["2024":] for n in ("open", "fund"))
for x in (o, fu): x.index = x.index.tz_localize(None).astype("datetime64[ns]")
no, nf = {}, {}
for k in C:                                                                                                                                       # December 2026
    s = k.upper() + "USDT"; a = js(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=4h&startTime=1795996800000&limit=400", D / f"dec/{k}.gz", small=True); b = js(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}&startTime=1795996800000&limit=500", D / f"dec/{k}_f.gz", small=True)
    no[k] = pd.Series({pd.Timestamp(r[0], unit="ms"): float(r[1]) for r in a}); g = pd.Series({pd.Timestamp(int(r["fundingTime"]) // 1000, unit="s").floor("4h"): float(r["fundingRate"]) for r in b}); nf[k] = g
no, nf = pd.DataFrame(no), pd.DataFrame(nf); no.index = no.index.astype("datetime64[ns]"); nf.index = nf.index.astype("datetime64[ns]"); m = no.index.intersection(o.index); print("overlap with the panel, worst price gap", float((no.loc[m] / o.loc[m] - 1).abs().max().max()), "new bars to", no.index[-1]); o = pd.concat([o, no[no.index > o.index[-1]]]); fu = pd.concat([fu, nf[nf.index > fu.index[-1]]]).reindex(o.index).fillna(0)
us = f.index[(f.index >= "2024-01-11") & (f.index <= o.index[-1] - pd.Timedelta("52h"))]; f = f.reindex(us); cf = fu.cumsum().shift(1).fillna(0); wk = pd.Series(us, us).diff().shift(-1).dt.days.fillna(1).to_numpy()
pc = lambda s, n: s.rolling(n, min_periods=min(n, 40)).rank(pct=True) - .5  # noqa: E731
def sig(f): return {"rank120": pc(f, 120), "rank60": pc(f, 60), "above0": f, "above_ma5": f - f.rolling(5).mean().shift(1), "above_ma20": f - f.rolling(20, min_periods=10).mean().shift(1)}
def leg(a, h, end):                                                                                                                                # entry h:00 UTC of the day after the flow day; exit at midnight that follows (0) or 24 h later (24)
    t0 = us + pd.Timedelta(days=1, hours=h); t1 = us + pd.Timedelta(days=2) + pd.Timedelta(hours=h if end else 0); return pd.Series(o[a].reindex(t1).to_numpy() / o[a].reindex(t0).to_numpy() - 1 - (cf[a].reindex(t1).to_numpy() - cf[a].reindex(t0).to_numpy()), us).fillna(0)
LEG = {(a, h, e): leg(a, h, e) for a in C for h in (4, 8, 12) for e in (0, 24)}
for h in (4, 8, 12):
    for e in (0, 24): LEG["all", h, e] = sum(LEG[a, h, e] for a in C) / 3
def run(f, cost=.0007, hs=(4, 8)):
    out = {}
    for (n, s), a, h, e, side in itertools.product(sig(f).items(), C + ["all"], hs, (0, 24), ("ls", "long")):
        p = np.sign(s).fillna(0).to_numpy(); p = np.clip(p, 0, None) if side == "long" else p; stay = (wk == 1) & (e == 24); q = np.r_[p[1:], 0]; keep_in = np.r_[False, stay[:-1]]; op = np.where(keep_in, np.abs(p - np.r_[0, p[:-1]]), np.abs(p)); cl = np.where(stay, 0, np.abs(p)); flip = 0 * q
        out[f"{n}|{a}|{h}h|{'24h' if e else 'midnight'}|{side}"] = p * LEG[a, h, e].to_numpy() - cost * (op + cl + flip)
    return pd.DataFrame(out, us)
def roll(R, K=10, start="2025-01-01"):
    out, pk = [], {}
    for s in pd.date_range(start, "2026-12-31", freq="6MS"):
        p, q = R[R.index < s - pd.Timedelta("2D")], R[(R.index >= s) & (R.index < s + pd.DateOffset(months=6))]
        if len(q): k = (p.mean() / p.std()).nlargest(K).index; out.append(q[k].mean(axis=1)); pk[str(s.date())] = list(k[:3])
    return pd.concat(out), pk
if __name__ == "__main__":
    R = run(f); s = R.apply(lambda x: x.mean() / x.std() * 252 ** .5); print(len(us), "flow days", us[0].date(), us[-1].date(), "| versions", R.shape[1], "positive", round(float((s > 0).mean()), 2), "median Sharpe", round(s.median(), 2)); P = pd.Series({k: v for k, v in s.items()}); ix = P.index.str.split("|", expand=True)
    for l in range(5): print("  median by", dict(P.groupby(ix.get_level_values(l)).median().round(2)))
    b = R["rank120|eth|8h|24h|ls"]; print("first rule, ETH 8h 24h", st(b, 252), yr(b), "| ETH until midnight", st(R["rank120|eth|8h|midnight|ls"], 252)); log("etf flow grid", [dict(name=k, **st(R[k], 252)) for k in R])
    for K in (1, 10, 40):
        z, pk = roll(R, K); z2, _ = roll(run(f, .0014), K); h12, _ = roll(run(f, hs=(12,)), K); print("ROLLING", K, st(z, 252), yr(z), "| 2x cost", st(z2, 252)["cagr"], "| entry 12h", st(h12, 252)["cagr"], h12.mean() / h12.std() * 252 ** .5, "| ex best year", ex_best(z)); w = (1 + z).resample("QE").prod() - 1
        if K == 10: print("   quarters", (w * 100).round(0).tolist(), "win rate", round(float((z > 0).mean()), 2), "picks", pk); Z = z
    d = R["2026-12":]; print("December 2026:", len(d), "days, rolling", round(float((1 + Z["2026-12":]).prod() - 1) * 100, 1), "% first rule", round(float((1 + b["2026-12":]).prod() - 1) * 100, 1), "%, versions up", round(float(((1 + d).prod() > 1).mean()), 2))
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 200; rng = np.random.default_rng(5); o_ = []
    for i in range(N): g = pd.Series(np.roll(f.to_numpy(), int(rng.integers(30, len(f) - 30))), us); q = run(g); z, _ = roll(q, 10); s_ = q.mean() / q.std() * 252 ** .5; o_.append((st(z, 252)["sh"], st(z, 252)["cagr"], s_.median(), s_.max(), st(q["rank120|eth|8h|24h|ls"], 252)["sh"]))
    a = np.array(o_, float); zs = st(Z, 252); print("placebo", N, "rolling Sharpe mean %.2f 95th %.2f, share as good as ours %.3f | median version: share as good %.3f | best version: %.3f | first rule: %.3f" % (a[:, 0].mean(), np.quantile(a[:, 0], .95), (a[:, 0] >= zs["sh"]).mean(), (a[:, 2] >= s.median()).mean(), (a[:, 3] >= s.max()).mean(), (a[:, 4] >= st(b, 252)["sh"]).mean())); log("etf flow rolling", [dict(name="rolling10", **zs)]); Z.to_frame("ret").to_parquet(D / "etf_roll.parquet")
