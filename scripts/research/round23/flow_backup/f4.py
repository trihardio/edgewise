"""Fresh days: 1 to 21 December 2026, a panel round 19 read once for its own frozen book. The cleaned book had never seen them."""
from c import *
sys.path.insert(0, str(RS / "round19/flowbook")); import december as DEC, core, v2
P = DEC.PX(); m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * .7))).mean(); s_ = lambda x, n: x.rolling(n, min_periods=int(n * .8)).sum(); sf = (2 * P.taker - 1) * P.qv; oi, oiv, ls, ta = (P.fact(k) for k in ("oi_last", "oiv_last", "ls_mean", "tta_mean"))
F = {f"tk{n}": m(P.taker, n) for n in (1, 3, 7, 14, 28)} | {f"fu{n}": m(P.fund, n) for n in (1, 3, 7, 14)} | {"flow_oi7": s_(sf, 7) / m(oiv, 7), "flow_oi28": s_(sf, 28) / m(oiv, 28), "ls7": m(ls, 7), "ls_chg": ls / m(ls, 30), "oi7": oi / oi.shift(7), "oi30": oi / oi.shift(30), "tta7": m(ta, 7)}
G = core.Sig.__new__(core.Sig); G.P, G.R, G.c = P, {k: v.to_numpy(np.float32) for k, v in F.items()}, {}; del F, oi, oiv, ls, ta, sf
src = open(ME / "f1.py", encoding="utf-8").read().split("base = grid()")[0].replace("core, v2, P, G = flow(); ", "").replace('TR = pd.read_parquet(RS / "round19/flowbook/data/T_trend.parquet")', "TR = v2.trend(P)"); exec(src)
T = {"as it is": grid(), "same window": grid("same window"), "moves 3-28": grid("moves 3-28")}
for k, t in T.items(): A_ = full(t); x, x2, y = pn(A_), pn(A_, 2.), pn(t); print(f"{k:14s} 1-21 December: full book {100*((1+x['2026-12']).prod()-1):+.2f}% (2x {100*((1+x2['2026-12']).prod()-1):+.2f}%), grid alone {100*((1+y['2026-12']).prod()-1):+.2f}%, days up {(x['2026-12']>0).sum()} of {len(x['2026-12'])} | check 2022 to Nov {st(x['2022':'2026-11'])['cagr']:.1f}% {st(x['2022':'2026-11'])['sh']:.2f}")
print("trend alone", round(100 * ((1 + pn(TR)["2026-12"]).prod() - 1), 2))
