"""The three Nasdaq files on the Nasdaq-100 as it was on each date (../ndx_rotation members), Yahoo daily bars from round 19 (dead tickers where
Yahoo still has them), 0.05% + 2 bps a side, $10,000 account. Checks the walker against the app's engine first (it has fixed targets here)."""
import itertools
import json

import duckdb

from base import *  # noqa: F403
from lemma.backtest import engine
from lemma.strategies.spec import target_distance
from lemma.ta.indicators import atr

STEMS = ["nasdaq-gap-drift", "nasdaq-harmonic-prz-swing", "nasdaq-oversold-reversal"]
NEW = {"FB": "META", "RIMM": "BB", "PCLN": "BKNG", "KFT": "MDLZ", "KRFT": "KHC", "YHOO": "AABA", "GOOG1": "GOOG", "CTRP": "TCOM", "SYMC": "GEN", "NLOK": "GEN", "VIP": "VEON", "FWLT": "", "LINTA": "QVCGA", "QVCA": "QVCGA", "ANTM": "ELV"}

if __name__ == "__main__":
    mem = pd.read_csv(RES / "round22/ndx_rotation/data/members.csv", parse_dates=["a", "b"]); mem["s"] = mem.tk.replace(NEW)
    con = duckdb.connect(); f = str(RES / "round19/us_factory/data/yh.parquet"); syms = sorted(set(mem.s) | {"QQQ"})
    y = con.execute(f"select * from '{f}' where d >= '2008-06-01' and sym in ({','.join(repr(s) for s in syms if s)})").df(); y["d"] = pd.to_datetime(y.d).astype("datetime64[ns]"); y = y.drop_duplicates(["sym", "d"]); y = y[(y.c > 0) & (y.v > 0)]
    idx = pd.DatetimeIndex(sorted(y[y.sym == "AAPL"].d)); have = set(y.sym); miss = sorted(set(mem.s) - have); m = {q: y.pivot(index="d", columns="sym", values=k).reindex(idx).astype("float64") for q, k in zip("OHLCV", "ohlcv")}
    m["R"] = m["C"]; m["val20"] = (m["C"] * m["V"]).rolling(20, min_periods=10).median(); L = pd.DataFrame(False, idx, m["C"].columns)
    for r in mem.itertuples():
        if r.s in L: L.loc[r.a:r.b, r.s] = True
    m["liq"] = L & m["C"].notna(); n_ = m["liq"].sum(axis=1); print("members", len(set(mem.s)), "without prices", len(miss), miss, "| priced members a day by year", n_.groupby(idx.year).mean().round(0).astype(int).to_dict(), idx[-1].date(), flush=True)
    for k in "OHL": m[k] = m[k].where(m[k] > 0).fillna(m["C"])
    m["H"] = np.maximum(m["H"], np.maximum(m["O"], m["C"])); m["L"] = np.minimum(m["L"], np.minimum(m["O"], m["C"]))
    T = Table(m, "us", np.full(len(m["C"].columns), 2e-4)); z = np.load(RES / "round22/ndx_rotation/data/ndx.npz", allow_pickle=True); q = pd.Series(np.nan_to_num(z["qqq"]), pd.DatetimeIndex(z["days"]).astype("datetime64[ns]")).reindex(idx).fillna(0); Q = (1 + q).cumprod(); print("QQQ", stats(q["2010":], 252), years(q["2010":]))
    bull = (Q > Q.rolling(200).mean()).to_numpy(); n = m["C"].shape; C = m["C"].to_numpy(); ln = {k: np.full(n, np.nan) for k in ("a14", "a22", "h22", "ma50", "ma100")}
    for j in T.k:
        df, k = bars(m, j); c = df.close; ln["a14"][k, j], ln["a22"][k, j], ln["h22"][k, j], ln["ma50"][k, j], ln["ma100"][k, j] = atr(df, 14), atr(df, 22), c.rolling(22).max(), c.rolling(50).mean(), c.rolling(100).mean()
    with np.errstate(invalid="ignore"): EX = {"trail 5 or ma100": (C < ln["h22"] - 5 * ln["a22"]) | (C < ln["ma100"]), "ma50": C < ln["ma50"], "60 days": np.zeros(n, bool)}
    out, R, rng, liq = {}, {}, np.random.default_rng(22), m["liq"].to_numpy(); START = "2010-01-01"; names = list(itertools.product(["none", "bull", "bear"], ["file", "file, no target"] + list(EX)))
    for stem in STEMS:
        sp = spec_of(stem); man = manage_of(sp); e, x, d, td = np.zeros(n, bool), np.zeros(n, bool), np.full(n, np.nan, "float32"), np.full(n, np.nan, "float32"); tg = sp.exit.get("target"); wm = float(sp.risk.get("max_position_pct", 20)) / 100; bad = tot = 0
        for q_, j in enumerate(T.k):
            df, k = bars(m, j); s = build_signals(sp, df); e[k, j], x[k, j], d[k, j] = s["long_entry"].to_numpy(bool), np.asarray(s["exit_long"], bool), s["stop_dist"].to_numpy(float); a = atr(df, 14).to_numpy(); c = df.close.to_numpy()
            td[k, j] = [target_distance(tg, d_, c_, a_ if np.isfinite(a_) else None) if np.isfinite(d_) else np.nan for d_, c_, a_ in zip(d[k, j].astype(float), c, a)]
            if q_ % 12 == 0:
                r = engine.run(sp, df, T.cols[j], costs=Costs(.05, .05, 2., 0.)).trades; b = T.b[j]; w = walk(b["o"], b["h"], b["l"], b["c"], np.flatnonzero(e[k, j]).tolist(), s["stop_dist"].to_numpy(float), x[k, j], b["lu"], b["ld"], b["slip"], b["tk"], man, None, .0005, .0005, td[k, j].astype(float)); tot += len(r)
                bad += abs(len(r) - len(w)) if len(r) != len(w) else int((np.abs((r.pnl / (r.entry * r.qty * 1.0005)).to_numpy() - np.array([v[5] for v in w])) > 1e-5).sum()) if len(r) else 0
        print(stem, "engine against walker:", tot, "trades,", bad, "different", flush=True); sig = dict(ent=e, xl=x, sd=d); kw = dict(start=START, wmax=wm, eq0=1e4)
        t = trades(T, sig, man, td=td); u = t[t.tin >= T.days.searchsorted(pd.Timestamp(START))]; s = med(T, trades(T, sig, man, td=td, every=True), 9, **kw)[1]; s2 = med(T, trades(T, sig, man, cost=2., td=td, every=True), 3, **kw)[1]; per = (e & liq).sum(axis=1); ent = np.zeros_like(liq)
        for i in np.flatnonzero(per): c = np.flatnonzero(liq[i] & np.isfinite(d[i])); ent[i, rng.choice(c, min(per[i], len(c)), replace=False)] = True
        r0 = med(T, trades(T, dict(sig, ent=ent), man, td=td, every=True), 5, **kw)[1]; late = s["2022":]
        out[stem] = dict(trades=len(u), days=int(u.sig.nunique()), win=round(100 * float((u.ret > 0).mean()), 1), avgR=round(float(u.R.mean()), 3), avg=round(100 * float(u.ret.mean()), 2), held=round(float((u.tout - u.tin).mean()), 1), **stats(s, 252), y22=stats(late, 252)["cagr"], sh22=stats(late, 252)["sh"], c2=stats(s2, 252)["cagr"], rnd=stats(r0, 252)["cagr"], years=years(s)); R[stem] = s
        print("  ", {k: v for k, v in out[stem].items() if k != "years"}, "\n   ", years(s), flush=True); plain = dict(man, tstop=None, soft=None, be=None, parts=[], locks=[], trail=None); g = []
        for gn, ex in names:
            gate = {"none": np.ones(len(idx), bool), "bull": bull, "bear": ~bull}[gn]
            t = trades(T, sig, man, gate, td=td, every=True) if ex == "file" else trades(T, sig, man, gate, every=True) if ex == "file, no target" else trades(T, sig, dict(plain, tstop=60 if ex == "60 days" else None), gate, xl=EX[ex], sd=(5 * ln["a14"]).astype("float32"), every=True)
            g.append(row(T, t, **kw))
        np.savez_compressed(DATA / f"grid_{stem}.npz", r=np.array([o[0] for o in g]).T, n=[o[1] for o in g], win=[o[2] for o in g], R=[o[3] for o in g], avg=[o[4] for o in g], names=np.array([" | ".join(v) for v in names]))
    R["QQQ"] = q["2010":]; pd.DataFrame(R).to_parquet(DATA / "base_ndx.parquet"); json.dump(out, open(DATA / "base_ndx.json", "w"))
