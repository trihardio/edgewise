"""Crypto next-day forecast: can the UTC daily candle that just closed call the direction and the range of the next one?

Rules, periods and pass marks: PREREG.md beside this file, written before any result on 2024 or later.
Index: a row is labelled with its candle's OPEN day t and holds only what is known at its close, T = t + 1 day.

scikit-learn (boosted trees, a design candidate only) is not a project dependency, so it comes from a scratch folder:
  PYTHONPATH=<folder with scikit-learn> .venv/bin/python scripts/research/crypto_daily/study.py design
Steps: design, range (2020 to 2023), test (decisions 2024-01-01 to 2026-11-30, runs once), fit (writes the app's model
file, config/crypto_daily_model.json.gz) and december (that file on the days after the test).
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
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import crypto_hourly_study as hs
import daily_data as data

from edgewise.brief import crypto_daily as daily
from edgewise.brief import crypto_hourly as hourly
from edgewise.brief.predict import _fit, _z

OUT = data.perp.CACHE.parents[1] / "results" / "research" / "crypto_daily"
DAY = daily.DAY
FIRST_FORECAST = pd.Timestamp("2021-01-01", tz="UTC")
DESIGN_END = pd.Timestamp("2024-01-01", tz="UTC")
TEST_END = pd.Timestamp("2026-12-01", tz="UTC")
LATE = 2026  # the year that must still beat its base rate alone
MODELS = [("logit", 0.1), ("logit", 1.0), ("logit", 10.0), ("trees", 2), ("trees", 4)]  # ridge, or leaves a tree
QS_ = hs.QS_


def build(end: pd.Timestamp) -> dict[str, tuple[pd.DataFrame, dict[str, list[str]], pd.DataFrame]]:
    """{side: (features, feature groups, outcomes)} from data stamped before `end`. `y`: the next candle's log move."""
    inp = data.inputs(end)
    d = inp["d"]
    ret = {"btc": np.log(d["close"]).diff(), "alts": daily._intraday(np.log1p(inp["alts"]["ret"]))["ret"].reindex(d.index)}
    return {side: (hourly.feature_frame(g), {k: list(v) for k, v in g.items()}, pd.DataFrame({"y": ret[side].shift(-1), "r0": ret[side]}))
            for side, g in daily.feature_groups(**inp).items()}


def trees(leaves: int):
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(learning_rate=0.03, max_iter=100, max_leaf_nodes=int(leaves), min_samples_leaf=40,
                                          l2_regularization=10.0, early_stopping=False, random_state=0)


def walk(x: pd.DataFrame, y: pd.Series, cols: list[str], model: str, param: float, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """P(up) for every decision in [start, end), each from a model that saw only outcomes finished before its quarter began."""
    cuts = [*pd.date_range(start, end, freq="QS", inclusive="left"), end]
    xa, ya, made = x[cols].to_numpy(float), y.to_numpy(float), x.index + DAY
    ok = np.isfinite(ya) & (ya != 0) & np.isfinite(xa[:, 0])
    parts = []
    for lo, hi in pairwise(cuts):
        tr = ok & np.asarray(made + DAY <= lo)  # a row decided at `made` has its outcome a day later: over by `lo`
        te = ok & np.asarray((made >= lo) & (made < hi))
        up = (ya[tr] > 0).astype(float)
        if model == "trees":
            pr = trees(param).fit(xa[tr], up).predict_proba(xa[te])[:, 1]
        else:
            mu, sd = np.nanmean(xa[tr], axis=0), np.nanstd(xa[tr], axis=0)
            sd[~(sd > 0)] = 1.0
            w = _fit(_z(xa[tr], mu, sd), up, param)
            pr = 1 / (1 + np.exp(-(np.c_[_z(xa[te], mu, sd), np.ones(te.sum())] @ w)))
        parts.append(pd.DataFrame({"p": pr, "base": up.mean(), "y": ya[te]}, index=x.index[te]))
    return pd.concat(parts)


def shuffle_p(wf: pd.DataFrame, runs: int = 10_000, seed: int = 7) -> float:
    """Share of shuffles of the outcomes among the days whose hit rate is at least the real one."""
    call, up = (wf["p"] > 0.5).to_numpy(), (wf["y"] > 0).to_numpy()
    rng = np.random.default_rng(seed)
    hits = np.array([(call == rng.permutation(up)).mean() for _ in range(runs)])
    return float((1 + (hits >= (call == up).mean()).sum()) / (1 + runs))


def design() -> None:
    rows = []
    for side, (x, groups, y) in build(DESIGN_END).items():
        allc = [c for v in groups.values() for c in v]
        sets = {"price": groups["price"], **{f"price+{k}": groups["price"] + v for k, v in groups.items() if k != "price"}, "all": allc}
        for name, cols in sets.items():
            for model, param in MODELS:
                wf = walk(x, y["y"], list(dict.fromkeys(cols)), model, param, FIRST_FORECAST, DESIGN_END)
                rows.append({"side": side, "set": name, "model": model, "param": param, **hs.score(wf, y["r0"])})
        print(side, "done", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "design.json").write_text(json.dumps(rows, default=float, indent=1))
    df = pd.DataFrame(rows)
    for side, g in df.groupby("side"):
        print(f"{side}: n={g['n'].iloc[0]}  best simple rule {g['best_rule'].iloc[0]} {g['best_rule_hit'].iloc[0]:.4f}")
    t = df.pivot_table(index=["set", "model", "param"], columns="side", values=["ll_gain_e4", "hit"])
    t["mean_gain"] = t["ll_gain_e4"].mean(axis=1)
    print(t.sort_values("mean_gain", ascending=False).round(4).head(12).to_string())
    print("candidates", len(t), "with a mean gain above zero", int((t["mean_gain"] > 0).sum()))


# ── range ───────────────────────────────────────────────────────────────────────────────────────────────────────
def range_data(end: pd.Timestamp) -> dict[str, tuple[pd.DataFrame, pd.DataFrame]]:
    """{side: (scale features, outcomes)}. Outcomes are log moves of the next candle from this close."""
    inp = data.inputs(end)
    d, feats = inp["d"], daily.range_features(inp["b"], inp["alts"])
    lc = np.log(d["close"])
    y = {"btc": pd.DataFrame({"close": lc.diff().shift(-1), "high": np.log(d["high"]).shift(-1) - lc, "low": np.log(d["low"]).shift(-1) - lc}),
         "alts": pd.DataFrame({"close": daily._intraday(np.log1p(inp["alts"]["ret"]))["ret"].reindex(d.index).shift(-1)})}
    return {side: (x.reindex(d.index), y[side]) for side, (x, _) in feats.items()}


def scale_fit(xa: np.ndarray, ya: np.ndarray, tr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mu, sd = xa[tr].mean(0), xa[tr].std(0)
    sd[~(sd > 0)] = 1.0
    return mu, sd, hs.fit_scale((xa[tr] - mu) / sd, np.abs(ya[tr]))


def walk_range(x: pd.DataFrame, y: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """The 10% and 90% bands by method for every decision in [start, end): `all` and `year` (the model, bands from all
    past moves or the last 365 days) and `flat` (unscaled past moves)."""
    cuts = [*pd.date_range(start, end, freq="QS", inclusive="left"), end]
    made, xa, ya = x.index + DAY, x.to_numpy(float), y.to_numpy(float)
    ok = np.isfinite(ya) & np.isfinite(xa).all(1)
    parts = []
    for lo, hi in pairwise(cuts):
        tr, te = ok & np.asarray(made + DAY <= lo), ok & np.asarray((made >= lo) & (made < hi))
        mu, sd, w = scale_fit(xa, ya, tr)
        sc = lambda m: np.exp(np.c_[(xa[m] - mu) / sd, np.ones(m.sum())] @ w)  # noqa: B023
        z, recent = ya[tr] / sc(tr), np.asarray(made[tr] >= lo - pd.Timedelta(days=365))
        q = {"all": np.outer(sc(te), np.quantile(z, QS_)), "year": np.outer(sc(te), np.quantile(z[recent], QS_)),
             "flat": np.tile(np.quantile(ya[tr], QS_), (te.sum(), 1))}
        parts.append(pd.DataFrame({"y": ya[te], **{f"{k}_{i}": v[:, i] for k, v in q.items() for i in (0, 1)}}, index=x.index[te]))
    return pd.concat(parts)


def score_range(wf: pd.DataFrame, m: str) -> dict:
    inside = (wf["y"] >= wf[f"{m}_0"]) & (wf["y"] <= wf[f"{m}_1"])
    loss, flat = hs.pinball(wf, m), hs.pinball(wf, "flat")
    return {"n": len(wf), "cover": inside.mean(), "by_year": inside.groupby((wf.index + DAY).year).mean().to_dict(),
            "pinball_bp": loss.mean() * 1e4, "better_than_flat_pct": (flat - loss).mean() / flat.mean() * 100,
            "better_than_flat_ci_bp": [v * 1e4 for v in hs.boot(flat - loss)], "width_pct": (wf[f"{m}_1"] - wf[f"{m}_0"]).mean() * 100}


def rng() -> None:
    rows = []
    for side, (x, y) in range_data(DESIGN_END).items():
        for name in y:
            wf = walk_range(x, y[name], FIRST_FORECAST, DESIGN_END)
            rows += [{"side": side, "what": name, "bands": m, **score_range(wf, m)} for m in ("all", "year", "flat")]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "range_design.json").write_text(json.dumps(rows, default=float, indent=1))
    for r in rows:
        yr = " ".join(f"{k}:{v:.3f}" for k, v in r["by_year"].items())
        print(f"{r['side']:<5}{r['what']:<6}{r['bands']:<5} n={r['n']} cover {r['cover']:.3f} ({yr})  pinball {r['pinball_bp']:.2f}bp  vs flat {r['better_than_flat_pct']:+.1f}%")
    t = pd.DataFrame(rows)
    print(t.groupby("bands")[["pinball_bp", "cover"]].mean().round(4).to_string())


# frozen on 2020 to 2023, before the test was read (PREREG.md, "Frozen choices")
FROZEN = {"features": "all", "model": "logit", "param": 1.0, "bands": "year"}


def test() -> None:
    """The frozen models on decisions 2024-01-01 to 2026-11-30. Runs once: a second read would turn the test into design."""
    f = OUT / "test.json"
    if f.exists():
        raise SystemExit(f"The test was already read: {f}")
    if not FROZEN:
        raise SystemExit("Freeze the choices first (FROZEN, and PREREG.md)")
    direction, ranges = [], []
    for side, (x, groups, y) in build(TEST_END).items():
        cols = list(dict.fromkeys(c for v in groups.values() for c in v))
        wf = walk(x, y["y"], cols, FROZEN["model"], FROZEN["param"], DESIGN_END, TEST_END)
        wf.to_parquet(OUT / f"test_{side}.parquet")
        s = hs.score(wf, y["r0"])
        s["shuffle_p"] = shuffle_p(wf)
        s["by_year"] = {int(k): hs.score(v, y["r0"]) for k, v in wf.groupby((wf.index + DAY).year)}
        late = wf[(wf.index + DAY).year == LATE]
        s["base_2026"] = float(max((late["y"] > 0).mean(), (late["y"] < 0).mean()))
        s["gates"] = {"beats_best_rule": bool(s["hit"] > s["best_rule_hit"]), "shuffle_5pct": bool(s["shuffle_p"] <= 0.05),
                      "beats_base_2026": bool(s["by_year"][LATE]["hit"] > s["base_2026"])}
        s["pass"] = all(s["gates"].values())
        direction.append({"side": side, **s})
    for side, (x, y) in range_data(TEST_END).items():
        for name in y:
            wf = walk_range(x, y[name], DESIGN_END, TEST_END)
            wf.to_parquet(OUT / f"test_range_{side}_{name}.parquet")
            s = score_range(wf, FROZEN["bands"])
            s["pass"] = bool(0.77 <= s["cover"] <= 0.83)
            ranges.append({"side": side, "what": name, **s})
    f.write_text(json.dumps({"frozen": FROZEN, "direction": direction, "range": ranges}, default=float, indent=1))
    show(direction, ranges)


def show(direction: list[dict], ranges: list[dict]) -> None:
    for s in direction:
        yr = "  ".join(f"{k} {v['hit'] * 100:.1f}/{v['best_rule_hit'] * 100:.1f} (n {v['n']})" for k, v in s["by_year"].items())
        print(f"{s['side']:<5} n={s['n']} hit {s['hit'] * 100:.2f} vs {s['best_rule']} {s['best_rule_hit'] * 100:.2f}  edge {s['edge'] * 100:+.2f} "
              f"[{s['edge_ci'][0] * 100:+.2f},{s['edge_ci'][1] * 100:+.2f}]  log-loss gain {s['ll_gain_e4']:.1f}e-4 [{s['ll_ci_e4'][0]:.1f},{s['ll_ci_e4'][1]:.1f}]  "
              f"shuffle p {s['shuffle_p']:.4f}\n      {LATE}: hit {s['by_year'][LATE]['hit'] * 100:.2f} vs base {s['base_2026'] * 100:.2f}  "
              f"calls at 55%: {s['sure_n']}, right {(s['sure_hit'] or 0) * 100:.1f}  typical move {s['abs_move_pct']:.2f}%\n"
              f"      gates {s['gates']} PASS={s['pass']}\n      by year hit/best rule: {yr}")
    for s in ranges:
        yr = " ".join(f"{k}:{v:.3f}" for k, v in s["by_year"].items())
        print(f"{s['side']:<5}{s['what']:<6} n={s['n']} cover {s['cover']:.4f} ({yr})  width {s['width_pct']:.2f}%  vs flat {s['better_than_flat_pct']:+.1f}% "
              f"[{s['better_than_flat_ci_bp'][0]:.2f},{s['better_than_flat_ci_bp'][1]:.2f}]bp  PASS={s['pass']}")


def fit() -> None:
    """The frozen models on every outcome finished by TEST_END, written as plain numbers for the app, with the test's
    record and a fixed sample of rows and answers (the tests check the app's own code against it)."""
    tested = json.loads((OUT / "test.json").read_text())
    out: dict = {"trained_to": TEST_END.isoformat(), "frozen": FROZEN, "sides": {}}
    ranges = range_data(TEST_END)
    for side, (x, groups, y) in build(TEST_END).items():
        cols = list(dict.fromkeys(c for v in groups.values() for c in v))
        xa, ya = x[cols].to_numpy(float), y["y"].to_numpy(float)
        tr = np.isfinite(ya) & (ya != 0) & np.isfinite(xa[:, 0])
        up = (ya[tr] > 0).astype(float)
        if FROZEN["model"] == "trees":
            clf = trees(FROZEN["param"]).fit(xa[tr], up)
            m = {"base": float(np.ravel(clf._baseline_prediction)[0]), "up_rate": float(up.mean()),
                 "trees": [[[-1 if n["is_leaf"] else int(n["feature_idx"]), float(n["num_threshold"]), int(n["left"]), int(n["right"]),
                             int(n["missing_go_to_left"]), float(n["value"])] for n in t[0].nodes] for t in clf._predictors]}
            truth = clf.predict_proba(xa[tr][-40:])[:, 1]
        else:
            mu, sd = np.nanmean(xa[tr], axis=0), np.nanstd(xa[tr], axis=0)
            sd[~(sd > 0)] = 1.0
            w = _fit(_z(xa[tr], mu, sd), up, FROZEN["param"])
            m = {"mu": mu.tolist(), "sd": sd.tolist(), "w": w.tolist(), "up_rate": float(up.mean())}
            truth = 1 / (1 + np.exp(-(np.c_[_z(xa[tr][-40:], mu, sd), np.ones(40)] @ w)))
        mine = np.array([daily.chance(m, r) for r in xa[tr][-40:]])
        if np.abs(mine - truth).max() > 1e-9:
            raise SystemExit(f"the app's chance differs from the study's by {np.abs(mine - truth).max()}")
        t = next(s for s in tested["direction"] if s["side"] == side)
        sm: dict = {"cols": cols, "direction": m, "range": {}, "gate": "passed" if t["pass"] else "failed",
                    "test": {"n": t["n"], "hit": t["hit"], "rule": t["best_rule"], "rule_hit": t["best_rule_hit"], "shuffle_p": t["shuffle_p"],
                             "hit_2026": t["by_year"][str(LATE)]["hit"], "base_2026": t["base_2026"], "calls": t["sure_n"],
                             "call_hit": t["sure_hit"], "move_pct": t["abs_move_pct"], "gates": t["gates"], "bands": {}}}
        rx, ry = ranges[side]
        sm["range_cols"] = list(rx)
        va = rx.to_numpy(float)
        for name in ry:
            za = ry[name].to_numpy(float)
            ok = np.isfinite(za) & np.isfinite(va).all(1)
            mu, sd, w = scale_fit(va, za, ok)
            z = za[ok] / np.exp(np.c_[(va[ok] - mu) / sd, np.ones(ok.sum())] @ w)
            recent = np.asarray(rx.index[ok] + DAY >= TEST_END - pd.Timedelta(days=365)) if FROZEN["bands"] == "year" else np.ones(ok.sum(), bool)
            sm["range"][name] = {"mu": mu.tolist(), "sd": sd.tolist(), "w": w.tolist(), "q": np.quantile(z[recent], QS_).tolist()}
            r = next(s for s in tested["range"] if s["side"] == side and s["what"] == name)
            sm["test"]["bands"][name] = {"cover": r["cover"], "n": r["n"], "gate": "passed" if r["pass"] else "failed"}
        last = np.flatnonzero(tr)[-10:]
        sm["check"] = {"x": [[None if np.isnan(v) else float(v) for v in xa[i]] for i in last], "p": [float(v) for v in mine[-10:]],
                       "v": va[last].tolist(), "bands": {k: [list(hourly.band(sm["range"][k], va[i])) for i in last] for k in sm["range"]},
                       "days": [str(x.index[i].date()) for i in last]}
        out["sides"][side] = sm
    with gzip.open(daily.MODEL, "wt", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"wrote {daily.MODEL} ({daily.MODEL.stat().st_size / 1e3:.1f} kB), sides {list(out['sides'])}")


def december() -> None:
    """The stored model on the decisions after the test (from 2026-12-01), which no other step reads."""
    m = daily.model()
    end = data.btc_1h().index[-1] + hourly.H
    ranges, rows = range_data(end), []
    for side, (x, _, y) in build(end).items():
        sm = m["sides"][side]
        made = x.index + DAY
        te = np.asarray(made >= TEST_END) & y["y"].notna().to_numpy()
        p = np.array([daily.chance(sm["direction"], r) for r in x.loc[te, sm["cols"]].to_numpy(float)])
        wf = pd.DataFrame({"p": p, "base": sm["direction"]["up_rate"], "y": y["y"][te]}, index=x.index[te])
        s = hs.score(wf, y["r0"])
        rx, ry = ranges[side]
        cover = {}
        for name in ry:
            bands = np.array([hourly.band(sm["range"][name], r) for r in rx.loc[te, sm["range_cols"]].to_numpy(float)])
            out = ry[name][te].to_numpy()
            cover[name] = [int(((out >= bands[:, 0]) & (out <= bands[:, 1])).sum()), int(te.sum())]
        rows.append({"side": side, "first": str(made[te][0].date()), "last": str(made[te][-1].date()), **s, "inside": cover,
                     "days": [{"made": str(t.date()), "p_up": float(q), "y": float(v)} for t, q, v in zip(made[te], p, wf["y"], strict=True)]})
        print(f"{side:<5} decisions {rows[-1]['first']} to {rows[-1]['last']} n={s['n']} hit {s['hit'] * 100:.1f} vs {s['best_rule']} {s['best_rule_hit'] * 100:.1f}"
              f"  calls {s['sure_n']}  inside the 80% band {cover}")
    (OUT / "december.json").write_text(json.dumps(rows, default=float, indent=1))


if __name__ == "__main__":
    steps = {"design": design, "range": rng, "test": test, "fit": fit, "december": december}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(f"usage: study.py {'|'.join(steps)}")
    steps[sys.argv[1]]()
