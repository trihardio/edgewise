"""Grade each cached run (run_batch.py) under each fix, one at a time and together. Writes regrade.csv."""
import hashlib, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
REPO = HERE / "cache/repo"
sys.path.insert(0, str(REPO / "src_orig"))
import numpy as np, pandas as pd, yaml, json
from edgewise.backtest import batch, grade, metrics
RISK = yaml.safe_load((REPO / "config/risk.yaml").read_text())
_C = {}

def closes(sym, tf, start, end):
    k = (sym, tf)
    if k not in _C:
        key = hashlib.md5(f"{sym}|{tf}|{start}|{end}".encode()).hexdigest()[:12]
        d = pd.read_csv(REPO / "data/cache" / f"{sym.replace(':', '-')}_{tf}_{key}.csv", usecols=["time", "close"])
        s = pd.Series(d.close.to_numpy(), pd.to_datetime(d.time, utc=True))
        _C[k] = s.groupby(s.index.normalize()).last()
    return _C[k]

def recs(t):
    out = batch.trade_records(t.assign(reason=t.reason.astype(str)), "", None)
    for r, s in zip(out, t.symbol): r["symbol"] = s
    return out

def pools(df, cut=None):
    """rows, pools as batch._run_job hands them to detail(); cut: a common date, or None = each stock's own 70%."""
    rows, ps = [], {}
    for sym, g in df.groupby("symbol"):
        c = pd.Timestamp(cut, tz="UTC") if cut else g.cut.iloc[0]
        a, b = g[g.x == 1], g[g.x == 2]
        o = a[a.entry_time >= c]
        ps[sym] = {"r": list(o.r), "trades": recs(o), "is_r": list(a.r[a.entry_time < c]), "wins": int((o.pnl > 0).sum()),
                   "x2": (float(b.r.mean()), len(b)) if len(b) else (None, 0),
                   "x2o": (float(b.r[b.entry_time >= c].mean()), int((b.entry_time >= c).sum())) if (b.entry_time >= c).any() else (None, 0)}
        rows.append({"symbol": sym, "error": None})
    return rows, ps

def mtm(trades, mode_tf, start, end, market, lot, order=0):
    """batch._walk's account with open positions valued at each day's close: (return %, drawdown %, taken)."""
    import random
    a, p, b = RISK["account"], RISK["position"], RISK["buckets"]
    bucket = (b["crypto_majors"] + b["crypto_alts"] if market == "crypto" else b[f"{market}_stocks"]) / 100
    eq0 = batch.MARKETS[market]["equity"]; rng = random.Random(order)
    ts = sorted([t for t in trades if t["entry"] != t["stop"]], key=lambda t: (t["entry_time"], t["exit_time"], t["pct"], t["entry"], t["stop"]))
    ts = sorted(ts, key=lambda t: (t["entry_time"], rng.random()))
    if not ts: return (0.0, 0.0, 0)
    bal, open_, book = eq0, [], []
    def close(t0, inc):
        nonlocal bal
        for q in sorted([q for q in open_ if q["exit_time"] < t0 or (inc and q["exit_time"] == t0)], key=lambda q: q["exit_time"]):
            open_.remove(q); bal += q["cost"] * q["pct"] / 100
    for t in ts:
        close(t["entry_time"], False)
        per = abs(t["entry"] - t["stop"]); used = sum(q["cost"] for q in open_)
        qty = min(a["risk_per_trade_pct"] / 100 * bal, a["max_open_risk_pct"] / 100 * bal - sum(q["risk"] for q in open_)) / per
        qty = min(qty, p["max_position_pct"] / 100 * bal / t["entry"], (min(bucket * bal, bal) - used) / t["entry"])
        qty = np.floor(max(qty, 0) / lot) * lot if lot >= 1 else max(qty, 0)
        if qty <= 0: continue
        q = {**t, "cost": qty * t["entry"], "risk": qty * per}; open_.append(q); book.append(q)
    days = pd.date_range(pd.Timestamp(ts[0]["entry_time"], unit="s", tz="UTC").normalize(), pd.Timestamp(max(t["exit_time"] for t in ts), unit="s", tz="UTC").normalize())
    pnl = pd.Series(0.0, days)
    for q in book:
        e, x = (pd.Timestamp(q[k], unit="s", tz="UTC").normalize() for k in ("entry_time", "exit_time"))
        d = 1 if q["side"] == "long" else -1
        c = closes(q["symbol"], mode_tf, start, end).reindex(days, method="ffill")
        live = d * (c[(days >= e) & (days < x)] / q["entry"] - 1) * q["cost"]
        pnl[live.index] += live.to_numpy(); pnl[days >= x] += q["cost"] * q["pct"] / 100
    eq = eq0 + pnl
    return 100 * (eq.iloc[-1] / eq0 - 1), 100 * float((eq / eq.cummax().clip(lower=eq0) - 1).min()), len(book)

def month_p05(trades, draws=2000):
    """5th percentile of mean R when whole entry months (all stocks together) are resampled."""
    s = pd.DataFrame([(pd.Timestamp(t["entry_time"], unit="s").to_period("M"), t["r"]) for t in trades], columns=["m", "r"]).groupby("m").r.agg(["sum", "size"]).to_numpy()
    k = np.random.default_rng(0).integers(0, len(s), (draws, len(s)))
    return float(np.percentile(s[k, 0].sum(1) / s[k, 1].sum(1), 5)), len(s)

def judge(df, mode, market, kind=None, cut=None, x2oos=False, dd=None):
    rows, ps = pools(df, cut)
    if x2oos:
        for v in ps.values(): v["x2"] = v["x2o"]
    info, trades, _ = batch.detail(rows, ps, mode, market, 1.0, 100 if market == "idx" else 1)
    if dd is not None:
        info["stats"]["oos"]["max_drawdown_pct"] = dd
        info["gates"] = metrics.gates(info["stats"]["oos"], info["stats"]["is"], {"expectancy_r": info["stats"]["x2_expectancy_r"]}); info["verdict"] = metrics.verdict(info["gates"])
    sr = {}
    for t in trades: sr.setdefault(t["symbol"], []).append(t["r"])
    w = [t["pct"] for t in trades if t["pct"] > 0]
    full = {"batch": True, "mode": mode, "gates": info["gates"], "verdict": info["verdict"], "stock_r": sr,
            "summary": {"pooled_avg_win_pct": float(np.mean(w)) if w else None},
            "stats": {"oos": info["stats"]["oos"], "is": info["stats"]["is"], "x2": {"expectancy_r": info["stats"]["x2_expectancy_r"]}}}
    return grade.grade_result(full, kind), info, trades

if __name__ == "__main__":
    out = []
    jobs = {}
    for p in (REPO / "data/results/batch").glob("*.json"):
        j = json.loads(p.read_text())
        if j.get("status") == "done" and j["universe"] != "custom": jobs.setdefault(Path(j["spec"]).stem, []).append(j)
    for f in sorted((HERE / "cache/runs").glob("*.parquet")):
        slug, tag = f.stem.split("__"); df = pd.read_parquet(f)
        sym = df.symbol.iloc[0]; mk = batch.market_of(sym); mode = "intraday" if "intraday" in slug else "swing"; tf = df.tf.iloc[0]
        j = max((j for j in jobs[slug] if mk != "crypto" or "top" in j["universe"]), key=lambda j: j["started"])
        s, e = ("2024-12-08", "2026-11-28") if mode == "intraday" else (j["start"], j["end"])
        cut = (pd.Timestamp(s) + 0.7 * (pd.Timestamp(e) - pd.Timestamp(s))).strftime("%Y-%m-%d")
        g0, i0, t0 = judge(df, mode, mk)
        lot = 0 if mk == "crypto" else 100 if mk == "idx" else 1
        m = [mtm(t0, tf, s, e, mk, lot, k) for k in range(5)]
        ret, ddm, taken = (float(np.median([x[k] for x in m])) for k in range(3))
        p05, months = month_p05(t0)
        g1, i1, t1 = judge(df, mode, mk, cut=cut)
        g2, i2, _ = judge(df, mode, mk, x2oos=True)
        g3, i3, _ = judge(df, mode, mk, dd=ddm)
        o = i0["stats"]["oos"]; q = i1["stats"]["oos"]
        yrs = (pd.Timestamp(t0[-1]["exit_time"], unit="s") - pd.Timestamp(min(t["entry_time"] for t in t0), unit="s")).days / 365.25
        out.append({"slug": slug, "tag": tag, "grade": g0["grade"], "score": g0["score"], "n": o["trades"], "exp": o["expectancy_r"], "pf": o["profit_factor"], "dd_pool": o["max_drawdown_pct"],
                    "dd_demo_closed": i0["demo"]["max_drawdown_pct"], "dd_mtm": round(ddm, 1), "ret_mtm": round(ret, 1), "taken": taken, "years": round(yrs, 2),
                    "is_exp": i0["stats"]["is"].get("expectancy_r"), "x2_all": i0["stats"]["x2_expectancy_r"], "x2_oos": i2["stats"]["x2_expectancy_r"], "month_p05": round(p05, 3), "months": months,
                    "datecut_grade": g1["grade"], "datecut_n": q.get("trades"), "datecut_exp": q.get("expectancy_r"), "datecut_is": i1["stats"]["is"].get("expectancy_r"), "datecut_dd": q.get("max_drawdown_pct"),
                    "x2oos_grade": g2["grade"], "ddmtm_grade": g3["grade"], "failed": " ".join(k for k, v in i0["gates"].items() if not v["pass"]), "why": g0["reasons"][0][:90]})
    r = pd.DataFrame(out); r.to_csv(HERE / "regrade.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
    print(r[["slug", "tag", "grade", "n", "exp", "is_exp", "dd_pool", "dd_demo_closed", "dd_mtm", "ret_mtm", "x2_all", "x2_oos", "month_p05", "datecut_grade", "datecut_n", "datecut_exp", "datecut_is", "x2oos_grade", "ddmtm_grade"]].to_string(index=False))
