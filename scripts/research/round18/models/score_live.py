"""Score every live and shadow forecast on its own log (read only). Writes live.json and prints a digest."""
import json, sys, time, urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from edgewise.brief import conformal as cf, tournament as tn  # noqa: E402

OUT = Path(__file__).resolve().parent
NOW = time.time()
R = {"scored_at": pd.Timestamp.now(tz="UTC").isoformat()}
D183 = int(pd.Timestamp("2026-12-10 05:00", tz="UTC").timestamp())  # conformal bands and the shadow log went live
rng = np.random.default_rng(18)


def share(ok, days=None):
    ok = np.asarray(ok, float)
    n = len(ok)
    o = {"n": n, "share": round(float(ok.mean()), 4) if n else None, "wilson": [round(v, 3) for v in cf.wilson(ok.sum(), n)] if n else None}
    if days is not None and n:  # day-block bootstrap: hours of one day are not independent
        g = pd.DataFrame({"ok": ok, "d": np.asarray(days)}).groupby("d")["ok"].agg(["sum", "count"]).to_numpy(float)
        i = rng.integers(0, len(g), (4000, len(g)))
        b = g[i].sum(1)
        o["day_block_ci"] = [round(float(v), 3) for v in np.quantile(b[:, 0] / b[:, 1], [.025, .975])]
        o["days"] = len(g)
    return o


def winkler(lo, hi, y, a=.2):
    return hi - lo + 2 / a * (np.maximum(lo - y, 0) + np.maximum(y - hi, 0))


def bands(log, key, hours):
    """Model band and the band shown (the conformal q replayed exactly as the app does)."""
    log = log.sort_values("as_of").copy()
    t = log["as_of"].to_numpy(float) / 3600
    got = cf.live(key, t, np.where(log["y"].notna(), t + hours, np.inf), cf.scores(log["lo"], log["hi"], log["y"]), NOW / 3600)
    log["alo"], log["ahi"] = cf.adjust(log["lo"], log["hi"], got["issued"])
    return log


def range_row(g):
    g = g[g["y"].notna()]
    d = g["as_of"] // 86400
    f = lambda lo, hi: {**share((g["y"] >= g[lo]) & (g["y"] <= g[hi]), d), "width_pct": round(float((g[hi] - g[lo]).mean() * 100), 3),
                        "interval_score_pct": round(float(winkler(g[lo], g[hi], g["y"]).mean() * 100), 3)}
    return {"model": f("lo", "hi"), "shown": f("alo", "ahi")} if len(g) else None


def direction(p, y, days):
    p, y = np.asarray(p, float), np.asarray(y, float)
    k = np.isfinite(p) & np.isfinite(y) & (y != 0)
    p, u, days = p[k], y[k] > 0, np.asarray(days)[k]
    if not len(p):
        return None
    ok = (p > .5) == u
    return {**share(ok, days), "up_share": round(float(u.mean()), 3), "brier": round(float(((p - u) ** 2).mean()), 4),
            "log_loss": round(float(-np.log(np.where(u, p, 1 - p)).mean()), 4), "p_two_sided_vs_half": round(binomtest(int(ok.sum()), len(ok)).pvalue, 3)}


# crypto hourly
h = pd.read_csv(ROOT / "data/crypto-forecasts.csv")
R["hourly_range"], R["hourly_direction"] = {}, {}
for (side, n), g in h.groupby(["side", "h"]):
    g = bands(g, f"hourly:{side}_close{n}", n)
    R["hourly_range"][f"{side}{n}"] = {"since_D183": range_row(g[g.as_of >= D183]), "before": range_row(g[g.as_of < D183])}
    R["hourly_direction"][f"{side}{n}"] = direction(g["p_up"], g["y"], g["as_of"] // 86400)
rc = pd.read_csv(ROOT / "data/crypto-hourly-reach.csv")
for (w, n), g in rc.groupby(["what", "h"]):
    g = bands(g, f"hourly:btc_{w}{n}", n)
    R["hourly_range"][f"btc_{w}{n}"] = {"since_D183": range_row(g[g.as_of >= D183]), "before": range_row(g[g.as_of < D183])}

# crypto next day
d = pd.read_csv(ROOT / "data/crypto-daily-forecasts.csv")
R["daily_range"], R["daily_direction"] = {}, {}
for (side, w), g in d.groupby(["side", "what"]):
    R["daily_range"][f"{side}_{w}"] = range_row(bands(g, f"daily:{side}_{w}", 24))
    if w == "close":
        R["daily_direction"][side] = direction(g["p_up"], g["y"], g["as_of"])

# IHSG: the saved briefs' 80% and 50% band against the next session's low and high
px = pd.read_parquet(ROOT / "data/cache/brief/predict_daily.parquet", columns=["^JKSE", "^JKSE:high", "^JKSE:low"]).dropna()
rows = []
for f in sorted((ROOT / "data/briefs").glob("2026-*.json")):
    b = json.loads(f.read_text())
    r = (b.get("index") or {}).get("range_next") or {}
    day = pd.Timestamp(f.stem)
    nx = px.index[px.index > day]
    if not r or not len(nx):
        continue
    x = px.loc[nx[0]]
    built = pd.Timestamp(b["built_at"]).tz_convert("Asia/Jakarta")
    late = bool(built > (nx[0] + pd.Timedelta(hours=9)).tz_localize("Asia/Jakarta"))
    rows.append({"date": f.stem, "built": str(built)[:16], "built_after_next_open": late, "unfinished": bool(nx[0].date() >= pd.Timestamp.now(tz="Asia/Jakarta").date()),
                 **{f"in{k}{s}": bool(x["^JKSE:low"] >= r[f"low{k}{s}"] and x["^JKSE:high"] <= r[f"high{k}{s}"])
                    for k in (50, 80) for s in ("", "_model") if f"low{k}{s}" in r}})
ih = pd.DataFrame(rows)
ih = ih[~ih.unfinished]
R["ihsg_rows"] = ih.to_dict("records")
R["ihsg_range"] = {c: share(ih[c].dropna().astype(float)) for c in ih if c.startswith("in")}
on = ih[~ih.built_after_next_open]
R["ihsg_range_on_time"] = {c: share(on[c].dropna().astype(float)) for c in ih if c.startswith("in")}

# tournaments: the app's own standings code on the real outcomes
lg = tn.read()
y_i = np.log(px["^JKSE"]).diff().shift(-1).dropna()
y_i = y_i[[t.date() < pd.Timestamp.now(tz="Asia/Jakarta").date() for t in y_i.index]]
y_i.index = [int(pd.Timestamp(i).tz_localize("UTC").timestamp()) for i in y_i.index]
out = {"ihsg_0845": {"next": y_i}, "ihsg_1630": {"next": y_i},
       "crypto_1h": {s: h[(h.side == s) & (h.h == 1)].set_index("as_of")["y"].dropna() for s in ("btc", "alts")},
       "crypto_1d": {s: d[(d.side == s) & (d.what == "close")].set_index("as_of")["y"].dropna() for s in ("btc", "alts")}}
R["tournament"] = {}
for fam, sides in out.items():
    for side, y in sides.items():
        st = tn.standings(fam, side, y, lg)
        g = lg[(lg.family == fam) & (lg.target == side)].pivot(index="as_of", columns="model", values="p_up")
        yy = y.reindex(g.index)
        probs = {}
        for m in g:
            k = yy.notna() & (yy != 0) & g[m].notna() & g["champion"].notna()
            u = (yy[k] > 0).to_numpy()
            p, c = g.loc[k, m].to_numpy(), g.loc[k, "champion"].to_numpy()
            b, bc = (p - u) ** 2, (c - u) ** 2
            probs[m] = {"n": int(k.sum()), "hit": round(float(((p > .5) == u).mean()), 3), "wilson": [round(v, 3) for v in cf.wilson(((p > .5) == u).sum(), k.sum())],
                        "brier": round(float(b.mean()), 5), "champion_brier_same_rows": round(float(bc.mean()), 5)}
        R["tournament"][f"{fam}/{side}"] = {"min_n": st["min_n"], "promoted": st["promoted"], "scores": probs,
                                            "challengers": [{k: c[k] for k in ("model", "n", "hit", "champion_hit", "commoner", "p", "p_holm", "passes")} for c in st["challengers"]]}

# World week: a call counts only when the file was built before the week it forecasts opened
wk = pd.read_parquet(ROOT / "data/cache/brief/week_daily.parquet")
ww = []
for f in sorted((ROOT / "data/briefs/week").glob("*.json")):
    b = json.loads(f.read_text())
    s, e, n0 = (pd.Timestamp(b["week"][k]) for k in ("end", "next_end", "next_start"))
    built = pd.Timestamp(b["built_at"])
    for c in b["calls"]:
        r = c.get("range")
        x = wk[c["key"]].dropna()
        x = x[x.index <= e]
        if not r or not len(x) or (e - x.index[-1]).days > 4 or x.index[-1] < n0:
            continue
        lo, hi = r.get("lo_level"), r.get("hi_level")
        ww.append({"week": f.stem, "built": str(built)[:16], "on_time": bool(built.tz_convert("UTC") < n0.tz_localize("UTC")), "key": c["key"],
                   "complete": bool(x.index[-1] >= e - pd.Timedelta(days=1)), "last_bar": str(x.index[-1].date()),
                   "in": bool(lo <= x.iloc[-1] <= hi) if lo is not None else None, "hit": bool((x.iloc[-1] > c["last"]) == (c["p_up"] > .5))})
w = pd.DataFrame(ww)
R["world_week"] = {} if w.empty else {f"{k[0]} on_time={k[1]} complete={k[2]}": {"range": share(g["in"].dropna().astype(float)), "dir": share(g["hit"].astype(float)), "built": g["built"].iloc[0], "last_bar": g["last_bar"].max()}
                                       for k, g in w.groupby(["week", "on_time", "complete"])}

# logging faults
def gaps(ts, step, end):
    ts = sorted(set(int(t) for t in ts))
    want = np.arange(ts[0], end + 1, step)
    return {"first": str(pd.Timestamp(ts[0], unit="s")), "last": str(pd.Timestamp(ts[-1], unit="s")), "expected": len(want), "logged": len(ts),
            "missed": len(want) - len(ts), "share_logged": round(len(ts) / len(want), 3)}


end_h = int(NOW // 3600 * 3600)
F = {"hourly": gaps(h.as_of, 3600, end_h), "daily": gaps(d.as_of, 86400, int(NOW // 86400 * 86400)),
     "hourly_since_shadow": gaps(h[h.as_of >= D183].as_of, 3600, end_h)}
c1 = lg[lg.family == "crypto_1h"].drop_duplicates(["target", "as_of"])
late = (c1.made_at - c1.as_of) / 60
F["hourly_delay_min"] = {"median": round(late.median(), 1), "p95": round(late.quantile(.95), 1), "max": round(late.max(), 1), "over_5min": int((late > 5).sum()), "over_60min": int((late > 60).sum()), "n": len(late)}
dl = (d.made_at - d.as_of) / 3600
F["daily_delay_h"] = {"median": round(dl.median(), 2), "max": round(dl.max(), 2), "over_1h": sorted({str(pd.Timestamp(a, unit="s").date()) for a in d.as_of[dl > 1]})}
F["hourly_log_has_made_at"] = "made_at" in h
sh = lg[(lg.family == "crypto_1h") & (lg.model == "champion")].merge(h[h.h == 1], left_on=["target", "as_of"], right_on=["side", "as_of"], how="outer", indicator=True)
F["shadow_vs_log"] = {"shadow_not_in_log": int((sh._merge == "left_only").sum()), "log_not_in_shadow_since_D183": int(((sh._merge == "right_only") & (sh.as_of >= D183)).sum()),
                      "p_mismatch": int((abs(sh.p_up_x - sh.p_up_y) > 1e-9).sum())}
pv = h.pivot(index="as_of", columns=["side", "h"], values="y")
add = [abs(pv[(s, 1)] + pv[(s, 3)].reindex(pv.index + 3600).to_numpy() - pv[(s, 4)]).dropna().max() for s in ("btc", "alts")]
F["outcome_additivity_max_error"] = [float(a) for a in add]
F["unfilled_outcomes_due"] = int((h.y.isna() & (h.as_of + h.h * 3600 <= end_h - 3600)).sum())
hh = pd.to_datetime(h.drop_duplicates("as_of").as_of, unit="s")
allh = pd.date_range(hh.min(), pd.Timestamp(end_h, unit="s"), freq="h")
miss = allh.difference(hh)
F["missed_by_utc_hour"] = {int(k): int(v) for k, v in pd.Series(miss.hour).value_counts().sort_index().items()}
F["missed_by_day"] = {str(k): int(v) for k, v in pd.Series(miss.date).value_counts().sort_index().items()}
s_days = [str(pd.Timestamp(t).date()) for t in px.index if pd.Timestamp("2026-12-09") <= t <= pd.Timestamp("2026-12-21")]
for fam in ("ihsg_1630", "ihsg_0845"):
    got = {str(pd.Timestamp(a, unit="s").date()) for a in lg[lg.family == fam].as_of}
    F[fam] = {"sessions": len(s_days), "logged": len(got), "missed": [x for x in s_days if x not in got], "logged_not_a_session": sorted(got - set(s_days))}
R["faults"] = F

# outcomes against Binance's own candles (public endpoint the app already uses)
try:
    q = f"https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=1h&startTime={int(h.as_of.min() - 3600) * 1000}&limit=600"
    k = json.loads(urllib.request.urlopen(q, timeout=20).read())
    c = pd.Series([float(r[4]) for r in k], [int(r[0]) // 1000 + 3600 for r in k])
    g = h[(h.side == "btc") & h.y.notna()]
    e = np.log(c.reindex(g.as_of + g.h * 3600).to_numpy() / c.reindex(g.as_of).to_numpy()) - g.y.to_numpy()
    F["btc_outcomes_vs_binance"] = {"n": int(np.isfinite(e).sum()), "max_abs_error": float(np.nanmax(abs(e)))}
except Exception as ex:  # noqa: BLE001
    F["btc_outcomes_vs_binance"] = f"not checked: {type(ex).__name__}"
(OUT / "live.json").write_text(json.dumps(R, indent=1, default=str))
