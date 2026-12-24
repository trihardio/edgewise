"""The two new YAML files exactly as delivered: signals by the app, trades by the walker and again by the app's engine, accounts, green days,
what they say today; then both together, and trials.csv."""
import csv
import glob
import json

from base import *  # noqa: F403
from final import green
from hourly import TRIG, w1  # noqa: F401
from lemma.backtest import engine

YD = "scripts/research/round22/rule_files/yaml"; f = lambda s: {k: round(float(v), 2) for k, v in stats(s).items()}; Y = lambda s: {y: round(float(v), 1) for y, v in years(s).items()}
m = panel(); patch(m); T = Table(m); days, n = T.days, m["C"].shape; tot = bad = 0
def same(sp, df, sym, w):  # noqa: E302
    r = engine.run(sp, df, sym, costs=Costs(.15, .25, 0., 0.)).trades; a = (r.pnl / (r.entry * r.qty * 1.0015)).to_numpy() if len(r) else np.zeros(0); b = np.array([q[5] for q in w]); k = min(len(a), len(b)); return len(r), abs(len(a) - len(b)) + int((np.abs(a[:k] - b[:k]) > 1e-6).sum())
sp = spec_of("idx-year-high-leaders", YD); man = manage_of(sp); ent, xl, sd = np.zeros(n, bool), np.zeros(n, bool), np.full(n, np.nan, "float32")
for q, j in enumerate(T.k):
    df, k = bars(m, j); s = build_signals(sp, df); ent[k, j], xl[k, j], sd[k, j] = s["long_entry"].to_numpy(bool), np.asarray(s["exit_long"], bool), s["stop_dist"].to_numpy(float)
    if q % 10 == 0: b = T.b[j]; a, c = same(sp, df, T.cols[j], walk(b["o"], b["h"], b["l"], b["c"], np.flatnonzero(ent[k, j]).tolist(), s["stop_dist"].to_numpy(float), xl[k, j], b["lu"], b["ld"], np.zeros(len(k)), tick(b["h"]), man)); tot += a; bad += c
print("Year-High Leaders: engine", tot, "trades,", bad, "different from the walker"); sig = dict(ent=ent, xl=xl, sd=sd); kw = dict(risk=.03, wmax=.1)
for co in (1., 2.):
    R = [account(T, trades(T, sig, man, every=True, cost=co), seed=i, **kw) for i in range(9)] if co == 1. else [account(T, trades(T, sig, man, every=True, cost=co), seed=i, **kw) for i in range(3)]
    o = np.argsort([f(s["2013":])["cagr"] for s in R]); s = R[o[len(o) // 2]]; print(f"file as delivered (3% risk, 10%), costs x{co:g}: accounts 2013 on", sorted(f(q["2013":])["cagr"] for q in R), "| median", f(s["2013":]), "2022 on", f(s["2022":]), "2013-17", f(s["2013":"2017"]), Y(s), flush=True)
    if co == 1.: A = s
_, k = account(T, trades(T, sig, man, every=True), detail=True, seed=1, **kw); k = k[k.tin >= days.searchsorted(pd.Timestamp("2013-01-01"))]; print("trades taken since 2013", len(k), "buy days", k.tin.nunique(), "stocks", k.j.nunique(), "win", round(100 * float((k.ret > 0).mean()), 1), "R", round(float(k.R.mean()), 2), "avg", round(100 * float(k.ret.mean()), 1), "win size", round(100 * float(k.ret[k.ret > 0].mean()), 1), "loss", round(100 * float(k.ret[k.ret <= 0].mean()), 1), "held", round(float((k.tout - k.tin).mean()), 0), "green", green(A))
C_ = pd.read_parquet(DATA / "base_idx.parquet"); print("correlation with the old files", C_.corrwith(A).round(2).sort_values(ascending=False).head(6).to_dict()); r = m["reg"]; print("IHSG regime now", float(r.iloc[-1]), "since", str(r[r != r.iloc[-1]].index[-1].date()), "| last day with a buy signal", str(days[np.flatnonzero((ent & m["liq"].to_numpy()).any(1))[-1]].date()), "| strong and near the high on", str(days[-1].date()), [T.cols[j][4:] for j in T.k if (z_ := T.m["C"].iloc[-1, j]) == z_ and m["liq"].iloc[-1, j] and z_ >= .95 * T.cf[-250:, j].max() and T.cf[-1, j] / T.cf[-253, j] > 2][:12])

sp = spec_of("idx-intraday-opening-range-break-v4", YD); man = manage_of(sp); m["R"] = m["R"].ffill(); val = m["val20"].to_numpy(float); cols = {c[4:]: j for j, c in enumerate(m["C"].columns)}; P = []; tot = bad = 0; allt = []
for w, (a0, a1) in dict(replay=("2020-05-29", "2023-01-06"), design=("2025-04-24", "2026-12-21")).items():
    rows = []
    for q, code in enumerate(c for c in (w1.design_codes() if w == "design" else w1.replay_codes()) if c in cols):
        df = w1.bars(w, code)
        if len(df) < 400: continue
        df = df[~df.index.duplicated()]; df.attrs["symbol"] = f"IDX:{code}"; j = cols[code]; ld_ = w1.local_day(df.index); d = days.searchsorted(ld_); pv = np.maximum(np.minimum(d, len(days)) - 1, 0); liq = val[pv, j] >= FLOOR; dt = days[np.minimum(d, len(days) - 1)]
        if not liq.any(): continue
        o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close")); s = build_signals(sp, df); lu, ld = _locks(f"IDX:{code}", o, h, l, c); e = s["long_entry"].to_numpy(bool); dist = s["stop_dist"].to_numpy(float); x = np.asarray(s["exit_long"], bool); dl = df.close.groupby(dt).transform("last").to_numpy(float); jd = {pd.Timestamp(v).tz_localize(None).normalize() for v in w1.jump_days(df)}
        if e.any() and q % 8 == 0: a, b = same(sp, df, f"IDX:{code}", walk(o, h, l, c, np.flatnonzero(e).tolist(), dist, x, lu, ld, np.zeros(len(c)), tick(h), man)); tot += a; bad += b
        for a, i, p, x_, px, r_, ds, why in walk(o, h, l, c, np.flatnonzero(e & liq).tolist(), dist, x, lu, ld, tick(c) / c, tick(h), man):
            if not any(dt[i] < v <= dt[x_] for v in jd): k_ = min(d[i], len(days) - 1); rows.append((j, pv[a], k_, p * T.cf[k_, j] / dl[i], min(d[x_], len(days) - 1), r_, ds, 3))
    t = pd.DataFrame(rows, columns=["j", "sig", "tin", "pin", "tout", "ret", "dist", "why"]); t["R"] = t.ret / t.dist; allt.append(t); R = [account(T, t, start=a0, seed=i)[:a1] for i in range(9)]; o_ = np.argsort([f(s_)["cagr"] for s_ in R]); P.append(R[o_[4]]); g = t.groupby("tin").ret.mean(); print("Opening Range v4", w, len(t), "trades", t.tin.nunique(), "days", str(days[t.tin.min()].date()), str(days[t.tin.max()].date()), "win", round(100 * float((t.ret > 0).mean()), 1), "R", round(float(t.R.mean()), 2), "avg", round(100 * float(t.ret.mean()), 2), "t", round(float(g.mean() / g.std() * len(g) ** .5), 2), "without 5 best days", round(100 * float(g.drop(g.nlargest(5).index).mean()), 2), "| accounts", sorted(f(s_)["cagr"] for s_ in R), "median", f(P[-1]), Y(P[-1]), "green", green(P[-1]), flush=True)
print("Opening Range v4: engine", tot, "trades,", bad, "different"); B = pd.concat(P); B.rename("ret").rename_axis("date").to_csv(HERE / "returns_opening_range_v4.csv"); a = A.reindex(B.index); print("together on the same days: correlation", round(float(a.corr(B)), 2), "year-high", f(a), "opening range", f(B), "half each", f((a + B) / 2))
A["2013":].rename("ret").rename_axis("date").to_csv(HERE / "returns_year_high_leaders_yaml.csv")
rows = []; [rows.append((Path(p).stem[5:], str(v), int(k_), round(100 * float(a_), 2))) for p in sorted(glob.glob(str(DATA / "grid*_*.npz"))) for z in [np.load(p)] for v, k_, a_ in zip(z["names"], z["n"], z["r"].mean(0) * 242)]
for p in ("base_idx", "base_coin", "base_ndx", "base_delist", "base_listing", "base_ict", "base_v7"): rows += [(p, k, v.get("trades"), v.get("cagr")) for k, v in json.load(open(DATA / f"{p}.json")).items()]
h_ = pd.read_csv(DATA / "hourly_grid.csv"); rows += [(f"hourly {x.file}", f"{x.exit} | {x.gate}", x["1:n"] + x["2:n"], x.cagr) for _, x in h_.iterrows()]
rows += [("recovery state", f"idx3 grid of 108, version {i}", "", "") for i in range(108)] + [("leaders file, random order", f"idx4 grid of 64, version {i}", "", "") for i in range(64)] + [("strength floor on old files", f"idx5, 18 files x 2 floors, {i}", "", "") for i in range(36)] + [("recovery state, random order", f"idx5, {i}", "", "") for i in range(12)] + [("sizes, delays, slots", f"idx3 and idx5 checks, {i}", "", "") for i in range(14)] + [("hourly S>2 gate", f"hourly2, {i}", "", "") for i in range(45)] + [("hourly eight files in one account", f"hourly3, {i}", "", "") for i in range(4)]
with open(HERE / "trials.csv", "w", newline="", encoding="utf-8") as fh: w_ = csv.writer(fh); w_.writerow(["family", "version", "trades", "return_a_year_pct"]); w_.writerows(rows)
print("trials", len(rows))
