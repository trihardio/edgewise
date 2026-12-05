"""Crypto hourly forecast: can the last closed 1h candle call the direction and the range of the next 4 hours?

Rules, periods and pass marks: vault/30-Research/2026-12-01 Crypto hourly forecast.md, written before any result.
Index: a row is labelled with its candle's OPEN time and holds only what is known when that candle closes.

scikit-learn (boosted trees, design only) is not a project dependency, so it comes from a scratch folder:
  PYTHONPATH=<folder with scikit-learn> .venv/bin/python scripts/research/crypto_hourly_study.py design
Steps: design, refine, range (2020 to 2023), test (2024-01 to 2026-10, runs once), fit (writes the app's model file,
config/crypto_hourly_model.json.gz) and november (that file on November 2026, which no other step reads).
To refit each quarter: move END in crypto_perp_data.py, fetch the new months, then run `fit`.
"""

from __future__ import annotations

import gzip
import json
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_hourly_data as extra
import crypto_perp_data as perp
from scipy.optimize import minimize

from edgewise.brief import crypto_hourly as hourly_fc
from edgewise.brief.predict import _fit, _z

OUT = perp.CACHE.parents[1] / "results" / "research" / "crypto_hourly"
H, HORIZONS, WEEK = hourly_fc.H, hourly_fc.HORIZONS, hourly_fc.WEEK
DESIGN_END = pd.Timestamp("2024-01-01", tz="UTC")
FIRST_FORECAST = pd.Timestamp("2021-01-01", tz="UTC")
REFIT = "QS"  # the first day of each quarter
# boosted-tree sizes tried on design; "base" is the one round 1 used
TREES = {
    "base": {"learning_rate": 0.03, "max_iter": 150, "max_leaf_nodes": 8, "min_samples_leaf": 500},
    "long": {"learning_rate": 0.03, "max_iter": 300, "max_leaf_nodes": 8, "min_samples_leaf": 500},
    "slow": {"learning_rate": 0.015, "max_iter": 300, "max_leaf_nodes": 8, "min_samples_leaf": 500},
    "small": {"learning_rate": 0.03, "max_iter": 300, "max_leaf_nodes": 4, "min_samples_leaf": 500},
    "deep": {"learning_rate": 0.02, "max_iter": 200, "max_leaf_nodes": 16, "min_samples_leaf": 1000},
}


# ── inputs ──────────────────────────────────────────────────────────────────────────────────────────────────────
def hourly(sym: str, end: pd.Timestamp) -> pd.DataFrame:
    d = perp.load(sym, "1h")
    d = d[d.index < end]
    return d.reindex(pd.date_range(d.index[0], d.index[-1], freq="h"))


def basket(end: pd.Timestamp) -> pd.DataFrame:
    """The shared `basket` on the 50 most traded coins except Bitcoin, from each month's own list."""
    lists = {m: [s for s in v if s != "BTCUSDT"][:hourly_fc.TOP_N] for m, v in perp.members().items()}
    coins = sorted({s for v in lists.values() for s in v})
    c = pd.DataFrame({s: d["close"] for s in coins if (d := perp.load(s, "1h")) is not None})
    c = c[c.index < end]
    return hourly_fc.basket(c.reindex(pd.date_range(c.index[0], c.index[-1], freq="h")), lists)


def build(end: pd.Timestamp) -> dict[str, tuple[pd.DataFrame, dict[str, list[str]], pd.DataFrame]]:
    """{side: (features, feature groups, outcomes)}. Outcomes `y{h}` are log returns over the next h hours."""
    b = hourly("BTCUSDT", end)
    m15 = perp.load("BTCUSDT", "15m")
    last = m15[(m15.index < end) & (m15.index.minute == 45)]
    fund = pd.read_parquet(perp.CACHE / "funding" / "BTCUSDT.parquet")["rate"]
    prem, met, alts = extra.premium()["premium"], extra.metrics(), basket(end)
    groups = hourly_fc.feature_groups(
        b, last.set_axis(last.index - pd.Timedelta(minutes=45)), fund[fund.index < end], prem[prem.index < end],
        met.loc[met.index < end, "oi"], met.loc[met.index < end, "ls"], alts)
    ret = {"btc": np.log(b["close"]).diff(), "alts": np.log1p(alts["ret"].reindex(b.index))}
    out = {}
    for side, g in groups.items():
        y = pd.DataFrame({f"y{h}": ret[side].rolling(h).sum().shift(-h) for h in HORIZONS}, index=b.index)
        y["r0"] = ret[side]
        out[side] = (hourly_fc.feature_frame(g), {k: list(v) for k, v in g.items()}, y)
    return out


# ── walk-forward ────────────────────────────────────────────────────────────────────────────────────────────────
def walk(x: pd.DataFrame, y: pd.Series, h: int, cols: list[str], model: str, ridge: float,
         start: pd.Timestamp, end: pd.Timestamp, size: str = "base") -> pd.DataFrame:
    """P(up) for every hour in [start, end), each from a model that saw only outcomes finished before its quarter began."""
    cuts = [*pd.date_range(start, end, freq=REFIT, inclusive="left"), end]
    xa, ya, t = x[cols].to_numpy(float), y.to_numpy(float), x.index
    parts = []
    for lo, hi in pairwise(cuts):
        # a row labelled t closes at t + 1h and its outcome at t + 1h + h: both must be over by `lo`
        tr = np.asarray(t + H * (h + 1) <= lo) & np.isfinite(ya) & (ya != 0) & np.isfinite(xa[:, 0])
        te = np.asarray((t + H >= lo) & (t + H < hi)) & np.isfinite(ya) & (ya != 0) & np.isfinite(xa[:, 0])
        up = (ya[tr] > 0).astype(float)
        if model == "trees":
            from sklearn.ensemble import HistGradientBoostingClassifier
            clf = HistGradientBoostingClassifier(**TREES[size], l2_regularization=10.0, early_stopping=False, random_state=0)
            pr = clf.fit(xa[tr], up).predict_proba(xa[te])[:, 1]
        else:
            mu, sd = np.nanmean(xa[tr], axis=0), np.nanstd(xa[tr], axis=0)
            sd[~(sd > 0)] = 1.0
            w = _fit(_z(xa[tr], mu, sd), up, ridge)
            pr = 1 / (1 + np.exp(-(np.c_[_z(xa[te], mu, sd), np.ones(te.sum())] @ w)))
        parts.append(pd.DataFrame({"p": pr, "base": up.mean(), "y": ya[te]}, index=t[te]))
    return pd.concat(parts)


def boot(d: pd.Series, level: float = 0.95, runs: int = 4000, seed: int = 7) -> tuple[float, float]:
    """Interval of the mean of `d` from resampling whole calendar weeks."""
    wk = d.groupby(d.index.as_unit("s").asi8 // (7 * 86400)).agg(["sum", "count"]).to_numpy(float)
    pick = np.random.default_rng(seed).integers(0, len(wk), (runs, len(wk)))
    m = wk[pick, 0].sum(1) / wk[pick, 1].sum(1)
    return tuple(float(v) for v in np.quantile(m, [(1 - level) / 2, (1 + level) / 2]))


def score(wf: pd.DataFrame, r0: pd.Series) -> dict:
    up, p = wf["y"] > 0, wf["p"].clip(1e-6, 1 - 1e-6)
    ll = lambda q: -(np.log(q).where(up, np.log(1 - q)))
    gain = ll(wf["base"]) - ll(p)
    last = r0.reindex(wf.index)
    rules = {"always up": up, "always down": ~up, "repeat": (last > 0) == up, "reverse": (last <= 0) == up}
    best = max(rules, key=lambda k: rules[k].mean())
    hit = (p > 0.5) == up
    edge = hit.astype(float) - rules[best].astype(float)
    sure = (p - 0.5).abs() >= 0.05
    return {"n": len(wf), "ll_gain_e4": gain.mean() * 1e4, "ll_ci_e4": [v * 1e4 for v in boot(gain)],
            "ll_ci8_e4": [v * 1e4 for v in boot(gain, 1 - 0.05 / 8)],
            "hit": hit.mean(), "best_rule": best, "best_rule_hit": rules[best].mean(), "edge": edge.mean(), "edge_ci": boot(edge),
            "edge_ci8": boot(edge, 1 - 0.05 / 8),
            "sure_n": int(sure.sum()), "sure_days": int(wf.index[sure].normalize().nunique()),
            "sure_hit": float(hit[sure].mean()) if sure.any() else None, "abs_move_pct": wf["y"].abs().mean() * 100}


def design() -> None:
    data = build(DESIGN_END)
    rows = []
    for side, (x, groups, y) in data.items():
        allc = [c for v in groups.values() for c in v]
        sets = {"price": groups["price"], **{f"price+{k}": groups["price"] + v for k, v in groups.items() if k != "price"}, "all": allc}
        for h in HORIZONS:
            jobs = [(n, c, "logit", rg) for n, c in sets.items() for rg in (0.01, 0.1, 1.0)] + [("all", allc, "trees", 0.0)]
            for name, cols, model, ridge in jobs:
                cols = list(dict.fromkeys(cols))
                s = score(walk(x, y[f"y{h}"], h, cols, model, ridge, FIRST_FORECAST, DESIGN_END), y["r0"])
                rows.append({"side": side, "h": h, "set": name, "model": model, "ridge": ridge, **s})
        print(side, "done", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "design.json").write_text(json.dumps(rows, default=float, indent=1))
    df = pd.DataFrame(rows)
    for (side, h), g in df.groupby(["side", "h"]):
        print(f"\n{side} {h}h  n={g['n'].iloc[0]}  best simple rule {g['best_rule'].iloc[0]} {g['best_rule_hit'].iloc[0]:.3f}")
        for _, q in g.sort_values("ll_gain_e4", ascending=False).head(4).iterrows():
            print(f"  {q['set']:<14}{q['model']:<6}{q['ridge']:<5} gain {q['ll_gain_e4']:6.2f} [{q['ll_ci_e4'][0]:6.2f},{q['ll_ci_e4'][1]:6.2f}]"
                  f"  hit {q['hit']:.4f}  edge {q['edge'] * 100:5.2f}pt [{q['edge_ci'][0] * 100:5.2f},{q['edge_ci'][1] * 100:5.2f}]"
                  f"  sure {q['sure_n']} {q['sure_hit'] or 0:.3f}")


# ── range ───────────────────────────────────────────────────────────────────────────────────────────────────────
QS_ = (0.1, 0.9)


def range_data(end: pd.Timestamp) -> dict[str, tuple[pd.DataFrame, pd.DataFrame, pd.Series]]:
    """{side: (scale features, outcomes, last 24 hours' volatility)}. Outcomes are log moves from this close."""
    b = hourly("BTCUSDT", end)
    a = basket(end).reindex(b.index)
    lc = np.log(b["close"])
    ret = {"btc": lc.diff(), "alts": np.log1p(a["ret"])}
    out = {}
    for side, (x, var) in hourly_fc.range_features(b, a).items():
        y = pd.DataFrame({f"close{h}": ret[side].rolling(h).sum().shift(-h) for h in HORIZONS})
        if side == "btc":
            for h in HORIZONS:
                y[f"high{h}"] = np.log(b["high"].rolling(h).max().shift(-h)) - lc
                y[f"low{h}"] = np.log(b["low"].rolling(h).min().shift(-h)) - lc
        out[side] = (x, y, np.sqrt(var.rolling(24).mean()))
    return out


def fit_scale(x: np.ndarray, size: np.ndarray) -> np.ndarray:
    """Weights of log scale (bias last): mean of z + |move| x exp(-z), a Laplace likelihood, which large spikes barely move."""
    xb = np.c_[x, np.ones(len(x))]

    def loss(w: np.ndarray) -> tuple[float, np.ndarray]:
        z = xb @ w
        e = size * np.exp(-z)
        return float(np.mean(z + e)) + 5e-5 * float(w[:-1] @ w[:-1]), xb.T @ (1 - e) / len(z) + 1e-4 * np.r_[w[:-1], 0]

    w0 = np.zeros(xb.shape[1])
    w0[-1] = np.log(size.mean())
    return minimize(loss, w0, jac=True, method="L-BFGS-B", options={"maxiter": 500}).x


def walk_range(x: pd.DataFrame, y: pd.Series, h: int, v24: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """The 10% and 90% bands by method for every hour in [start, end): `all` and `year` (the model, its bands from all
    past moves or the last 365 days), `v24` (last 24 hours' volatility) and `flat` (unscaled past moves)."""
    cuts = [*pd.date_range(start, end, freq=REFIT, inclusive="left"), end]
    t, xa, ya = x.index, x.to_numpy(float), y.to_numpy(float)
    base = v24.to_numpy(float)
    ok = np.isfinite(ya) & np.isfinite(xa).all(1) & np.isfinite(base) & (base > 0)
    parts = []
    for lo, hi in pairwise(cuts):
        tr = ok & np.asarray(t + H * (h + 1) <= lo)
        te = ok & np.asarray((t + H >= lo) & (t + H < hi))
        mu, sd = xa[tr].mean(0), xa[tr].std(0)
        sd[~(sd > 0)] = 1.0
        w = fit_scale((xa[tr] - mu) / sd, np.abs(ya[tr]))
        sc = lambda m: np.exp(np.c_[(xa[m] - mu) / sd, np.ones(m.sum())] @ w)  # noqa: B023
        z, recent = ya[tr] / sc(tr), np.asarray(t[tr] >= lo - pd.Timedelta(days=365))
        q = {"all": np.outer(sc(te), np.quantile(z, QS_)), "year": np.outer(sc(te), np.quantile(z[recent], QS_)),
             "v24": np.outer(base[te], np.quantile(ya[tr] / base[tr], QS_)), "flat": np.tile(np.quantile(ya[tr], QS_), (te.sum(), 1))}
        parts.append(pd.DataFrame({"y": ya[te], **{f"{k}_{i}": v[:, i] for k, v in q.items() for i in (0, 1)}}, index=t[te]))
    return pd.concat(parts)


def pinball(wf: pd.DataFrame, m: str) -> pd.Series:
    return sum(np.maximum(q * (wf["y"] - wf[f"{m}_{i}"]), (q - 1) * (wf["y"] - wf[f"{m}_{i}"])) for i, q in enumerate(QS_))


def score_range(wf: pd.DataFrame, m: str) -> dict:
    inside = (wf["y"] >= wf[f"{m}_0"]) & (wf["y"] <= wf[f"{m}_1"])
    loss = pinball(wf, m)
    out = {"n": len(wf), "cover": inside.mean(), "by_year": inside.groupby((wf.index + H).year).mean().to_dict(), "pinball_bp": loss.mean() * 1e4}
    for b in ("v24", "flat"):
        d = pinball(wf, b) - loss
        out[f"better_than_{b}_pct"] = d.mean() / pinball(wf, b).mean() * 100
        out[f"better_than_{b}_ci_bp"] = [v * 1e4 for v in boot(d)]
    return out


def rng() -> None:
    rows = []
    for side, (x, y, v24) in range_data(DESIGN_END).items():
        for name in y:
            wf = walk_range(x, y[name], int(name[-1]), v24, FIRST_FORECAST, DESIGN_END)
            rows += [{"side": side, "what": name, "bands": m, **score_range(wf, m)} for m in ("all", "year", "v24", "flat")]
    (OUT / "range_design.json").write_text(json.dumps(rows, default=float, indent=1))
    for r in rows:
        if r["bands"] in ("all", "year") and r["what"][-1] in "14":
            yr = " ".join(f"{k}:{v:.3f}" for k, v in r["by_year"].items())
            print(f"{r['side']:<5}{r['what']:<7}{r['bands']:<5} cover {r['cover']:.3f} ({yr})  pinball {r['pinball_bp']:.2f}bp"
                  f"  vs 24h vol {r['better_than_v24_pct']:+.1f}% {np.round(r['better_than_v24_ci_bp'], 2)}  vs flat {r['better_than_flat_pct']:+.1f}%")
    t = pd.DataFrame(rows)
    print(t[t["bands"].isin(["all", "year"])].groupby("bands")[["pinball_bp", "cover"]].mean().round(4).to_string())


def refine() -> None:
    """Round 2 and the last on design: one tree size, with or without the logit, for all eight forecasts at once."""
    data = build(DESIGN_END)
    rows = []
    for side, (x, groups, y) in data.items():
        cols = list(dict.fromkeys(c for v in groups.values() for c in v))
        for h in HORIZONS:
            args = (x, y[f"y{h}"], h, cols)
            logit = walk(*args, "logit", 0.1, FIRST_FORECAST, DESIGN_END)
            for size in TREES:
                tree = walk(*args, "trees", 0.0, FIRST_FORECAST, DESIGN_END, size)
                for name, wf in ((size, tree), (f"{size}+logit", tree.assign(p=(tree["p"] + logit["p"]) / 2))):
                    rows.append({"side": side, "h": h, "model": name, **score(wf, y["r0"])})
        print(side, "done", flush=True)
    (OUT / "refine.json").write_text(json.dumps(rows, default=float, indent=1))
    df = pd.DataFrame(rows)
    t = df.pivot_table(index="model", columns=["side", "h"], values="ll_gain_e4").round(1)
    t["mean gain"] = t.mean(axis=1).round(2)
    t["mean hit"] = (df.groupby("model")["hit"].mean() * 100).round(2)
    print(t.sort_values("mean gain", ascending=False).to_string())


# frozen on 2020 to 2023, before the test was read (vault note, "Frozen choices")
FROZEN = {"features": "all", "model": "trees", "size": "slow", "bands": "year"}


def test() -> None:
    """The frozen models on 2024-01 to 2026-10. Runs once: a second read would turn the test into design."""
    f = OUT / "test.json"
    if f.exists():
        raise SystemExit(f"The test was already read: {f}")
    end, direction, ranges = perp.END, [], []
    for side, (x, groups, y) in build(end).items():
        cols = list(dict.fromkeys(c for v in groups.values() for c in v))
        for h in HORIZONS:
            wf = walk(x, y[f"y{h}"], h, cols, FROZEN["model"], 0.0, DESIGN_END, end, FROZEN["size"])
            wf.to_parquet(OUT / f"test_{side}_{h}.parquet")
            s = score(wf, y["r0"])
            s["by_year"] = {int(k): score(v, y["r0"]) for k, v in wf.groupby((wf.index + H).year)}
            s["pass"] = bool(s["ll_ci_e4"][0] > 0 and s["edge_ci"][0] > 0)
            s["pass_split_level"] = bool(s["ll_ci8_e4"][0] > 0 and s["edge_ci8"][0] > 0)
            direction.append({"side": side, "h": h, **s})
    for side, (x, y, v24) in range_data(end).items():
        for name in y:
            s = score_range(walk_range(x, y[name], int(name[-1]), v24, DESIGN_END, end), FROZEN["bands"])
            s["pass"] = bool(s["better_than_v24_ci_bp"][0] > 0 and s["better_than_flat_ci_bp"][0] > 0
                             and 0.78 <= s["cover"] <= 0.82 and all(0.75 <= v <= 0.85 for v in s["by_year"].values()))
            ranges.append({"side": side, "what": name, **s})
    f.write_text(json.dumps({"frozen": FROZEN, "direction": direction, "range": ranges}, default=float, indent=1))
    pt = lambda v: " ".join(f"{q * 100:5.2f}" for q in v)
    for s in direction:
        yr = "  ".join(f"{k} {v['hit'] * 100:.1f}/{v['best_rule_hit'] * 100:.1f}" for k, v in s["by_year"].items())
        print(f"{s['side']:<5}{s['h']}h n={s['n']} gain {s['ll_gain_e4']:6.2f} [{s['ll_ci_e4'][0]:6.2f},{s['ll_ci_e4'][1]:6.2f}]  hit {s['hit'] * 100:.2f}"
              f" vs {s['best_rule']} {s['best_rule_hit'] * 100:.2f}  edge {s['edge'] * 100:5.2f} [{pt(s['edge_ci'])}]  "
              f"PASS={s['pass']} split={s['pass_split_level']}\n      sure {s['sure_n']} hours on {s['sure_days']} days, hit {s['sure_hit'] * 100:.1f}"
              f"  typical move {s['abs_move_pct']:.2f}%  by year (hit/best rule): {yr}")
    for s in ranges:
        yr = " ".join(f"{k}:{v:.3f}" for k, v in s["by_year"].items())
        print(f"{s['side']:<5}{s['what']:<7} cover {s['cover']:.3f} ({yr}) vs v24 {s['better_than_v24_pct']:+.1f}% [{pt(np.array(s['better_than_v24_ci_bp']) / 100)}]bp"
              f" vs flat {s['better_than_flat_pct']:+.1f}% PASS={s['pass']}")


def fit() -> None:
    """The frozen models on everything finished by perp.END, written as plain numbers for the app. Exported trees are
    checked against scikit-learn's own answers before the file is saved."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    end = perp.END
    tested = {(s["side"], s["h"]): s for s in json.loads((OUT / "test.json").read_text())["direction"]}
    out: dict = {"trained_to": end.isoformat(), "frozen": FROZEN, "sides": {}}
    worst = 0.0
    for side, (x, groups, y) in build(end).items():
        cols = list(dict.fromkeys(c for v in groups.values() for c in v))
        sm: dict = {"cols": cols, "direction": {}, "range": {}, "test": {}}
        xa, closed = x[cols].to_numpy(float), x.index + H
        for h in HORIZONS:
            ya = y[f"y{h}"].to_numpy(float)
            tr = np.asarray(closed + H * h <= end) & np.isfinite(ya) & (ya != 0) & np.isfinite(xa[:, 0])
            clf = HistGradientBoostingClassifier(**TREES[FROZEN["size"]], l2_regularization=10.0, early_stopping=False, random_state=0)
            clf.fit(xa[tr], ya[tr] > 0)
            trees = [[[-1 if n["is_leaf"] else int(n["feature_idx"]), float(n["num_threshold"]), int(n["left"]), int(n["right"]),
                       int(n["missing_go_to_left"]), float(n["value"])] for n in t[0].nodes] for t in clf._predictors]
            m = {"base": float(np.ravel(clf._baseline_prediction)[0]), "up_rate": float((ya[tr] > 0).mean()), "trees": trees}
            sample = np.r_[np.random.default_rng(h).choice(np.flatnonzero(tr), 300, replace=False),
                           np.flatnonzero(tr & np.isnan(xa).any(1))[:100]]
            mine = np.array([hourly_fc.tree_chance(m, xa[i]) for i in sample])
            worst = max(worst, float(np.abs(mine - clf.predict_proba(xa[sample])[:, 1]).max()))
            sm["direction"][str(h)] = m
            t, late = tested[side, h], tested[side, h]["by_year"]["2026"]
            sm["test"][str(h)] = {"hit": t["hit"], "rule": t["best_rule"], "rule_hit": t["best_rule_hit"], "n": t["n"],
                                  "call_hit": t["sure_hit"], "calls": t["sure_n"], "hit_2026": late["hit"],
                                  "rule_hit_2026": late["best_rule_hit"], "move_pct": t["abs_move_pct"]}
        out["sides"][side] = sm
    if worst > 1e-9:
        raise SystemExit(f"exported trees differ from scikit-learn by {worst}")
    for side, (x, y, _) in range_data(end).items():
        sm = out["sides"][side]
        sm["range_cols"] = list(x)
        for name in y:
            h, xa, ya = int(name[-1]), x.to_numpy(float), y[name].to_numpy(float)
            tr = np.asarray(x.index + H * (h + 1) <= end) & np.isfinite(ya) & np.isfinite(xa).all(1)
            mu, sd = xa[tr].mean(0), xa[tr].std(0)
            sd[~(sd > 0)] = 1.0
            w = fit_scale((xa[tr] - mu) / sd, np.abs(ya[tr]))
            z = ya[tr] / np.exp(np.c_[(xa[tr] - mu) / sd, np.ones(tr.sum())] @ w)
            recent = np.asarray(x.index[tr] >= end - pd.Timedelta(days=365))
            sm["range"][name] = {"mu": mu.tolist(), "sd": sd.tolist(), "w": w.tolist(), "q": np.quantile(z[recent], QS_).tolist()}
    hourly_fc.MODEL.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(hourly_fc.MODEL, "wt", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"exported trees match scikit-learn to {worst:.1e}; wrote {hourly_fc.MODEL} ({hourly_fc.MODEL.stat().st_size / 1e6:.2f} MB)")


def november() -> None:
    """The stored model on November 2026, read through the app's own download code (open interest from the archive,
    because Binance's live history is only 30 days)."""
    lo, hi = pd.Timestamp("2026-11-01", tz="UTC"), pd.Timestamp("2026-11-30", tz="UTC")
    start = lo - hourly_fc.WARMUP * H
    idx = pd.date_range(start, hi - H, freq="h")
    b = hourly_fc.klines("BTCUSDT", "1h", start, hi).reindex(idx)
    old = hourly("BTCUSDT", perp.END)
    both = b.index.intersection(old.index)
    diff = (b.loc[both] - old.loc[both, b.columns]).abs().max()
    print(f"live against archive on {len(both)} October hours, largest difference: {diff.round(10).to_dict()}")
    q = hourly_fc.klines("BTCUSDT", "15m", start, hi)
    q = q[q.index.minute == 45]
    raw = hourly_fc._json("/fapi/v1/fundingRate", symbol="BTCUSDT", startTime=hourly_fc._ms(start - 240 * H),
                          endTime=hourly_fc._ms(hi) - 1, limit=1000)
    fund = pd.Series([float(r["fundingRate"]) for r in raw], pd.to_datetime([int(r["fundingTime"]) for r in raw], unit="ms", utc=True))
    prem = hourly_fc.klines("BTCUSDT", "1h", start, hi, "premiumIndexKlines")["close"]
    met = extra.metric_days(start, hi)
    lists = {m: [s for s in v if s != "BTCUSDT"][:hourly_fc.TOP_N] for m, v in perp.members().items() if m in set(idx.strftime("%Y-%m"))}
    coins = sorted({s for v in lists.values() for s in v})
    closes = pd.DataFrame({s: hourly_fc.klines(s, "1h", start, hi)["close"] for s in coins}).reindex(idx)
    alts = hourly_fc.basket(closes, lists)
    groups = hourly_fc.feature_groups(b, q.set_axis(q.index - pd.Timedelta(minutes=45)), fund, prem, met["oi"], met["ls"], alts)
    ret = {"btc": np.log(b["close"]).diff(), "alts": np.log1p(alts["ret"])}
    ranges, model = hourly_fc.range_features(b, alts), hourly_fc.model()
    rows = []
    for side, sm in model["sides"].items():
        x, v = hourly_fc.feature_frame(groups[side])[sm["cols"]], ranges[side][0][sm["range_cols"]]
        print(side, "missing in November:", {k: round(n, 3) for k, n in x[x.index >= lo - H].isna().mean().items() if n > 0})
        for h in HORIZONS:
            y = ret[side].rolling(h).sum().shift(-h)
            t = y.index[np.asarray((y.index + H >= lo) & (y.index + H * (h + 1) <= hi)) & y.notna().to_numpy() & (y != 0).to_numpy()]
            wf = pd.DataFrame({"p": [hourly_fc.tree_chance(sm["direction"][str(h)], r) for r in x.loc[t].to_numpy(float)],
                               "base": sm["direction"][str(h)]["up_rate"], "y": y[t]}, index=t)
            s = score(wf, ret[side])
            bands = np.array([hourly_fc.band(sm["range"][f"close{h}"], r) for r in v.loc[t].to_numpy(float)])
            inside = ((wf["y"] >= bands[:, 0]) & (wf["y"] <= bands[:, 1])).mean()
            rows.append({"side": side, "h": h, **s, "band_cover": inside})
            print(f"{side:<5}{h}h n={s['n']} gain {s['ll_gain_e4']:7.2f}  hit {s['hit'] * 100:.1f} vs {s['best_rule']} {s['best_rule_hit'] * 100:.1f}"
                  f"  calls {s['sure_n']} hit {(s['sure_hit'] or 0) * 100:.1f}  80% band held {inside * 100:.1f}%")
    (OUT / "november.json").write_text(json.dumps(rows, default=float, indent=1))


if __name__ == "__main__":
    steps = {"design": design, "refine": refine, "range": rng, "test": test, "fit": fit, "november": november}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(f"usage: crypto_hourly_study.py {'|'.join(steps)}")
    steps[sys.argv[1]]()
