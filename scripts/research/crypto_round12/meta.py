"""Crypto round 12, F1: meta-labeling of the bot's intraday level-limit plans (rules: PREREG.md, family F1).

The primary model is the bot's own plan (limits.for_coin: side, limit, stop, 2R target). The meta model is a logistic
regression, one per side, that predicts P(the protected trade wins | it fills) from facts known when the plan is made;
only plans scored in the top q of the training scores are taken. M1 = main effects; M2 = M1 plus every feature times
the three regime facts (regime-conditional, two-sided).

  meta.py build      features for every D-157 intraday plan -> data/results/research/crypto_round12/meta_features.parquet
  meta.py validate   fit on 2020-01..2022-12, choose model and cut on 2023-01..2024-06 -> meta_validation.json
  meta.py holdout    ONE look, 2024-07-01..2026-11-27, only if validation passed -> meta_holdout.json (refuses twice)

Features (cost in R enters as log stop %, the same information: cost R = round-trip cost % / stop %).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from ledger import OUT

ROOT = Path(__file__).resolve().parents[3]
R10 = ROOT / "data" / "results" / "research" / "crypto_round10" / "limit_plans"
SPOT = ROOT / "data" / "cache" / "binance_vision" / "spot_1h"
FEAT = OUT / "meta_features.parquet"
T_VAL = int(pd.Timestamp("2023-01-01", tz="UTC").timestamp())
T_HOLD = int(pd.Timestamp("2024-07-01", tz="UTC").timestamp())
T_END = int(pd.Timestamp("2026-11-28", tz="UTC").timestamp())
FLAGS = ["f_trend", "f_structure", "f_volume", "f_level", "f_relative_strength", "f_volatility"]
BASE = ["lvl_ob", "lvl_sr", *FLAGS, "stop_atr", "pull_atr", "atr_pct", "log_stop_pct", "perp", "hour_sin", "hour_cos",
        "btc_up", "btc_dn", "breadth", "ret24", "ret168", "btc_ret24", "btc_ret168", "log_qv24"]
REGIME = ["btc_up", "btc_dn", "breadth"]
QS = (0.05, 0.10, 0.20)
COLS = ["coin", "side", "t_dec", "level", *FLAGS, "met", "perp", "L", "stop", "target", "atr", "close", "filled",
        "fill_ts", "prot_r1", "prot_r2", "hold_r1"]


# ── features ────────────────────────────────────────────────────────────────────────────────────────────────────
def _bars(coin: str) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    p = SPOT / f"{coin}.parquet"
    if not p.exists():
        return None
    d = pd.read_parquet(p, columns=["close", "quote_volume"])
    return d.index.as_unit("s").asi8, d["close"].to_numpy(float), d["quote_volume"].to_numpy(float)


def _past(ts: np.ndarray, c: np.ndarray, qv: np.ndarray, t_dec: np.ndarray) -> dict:
    """Returns over 24 h and 168 h and 24 h quote volume from bars that closed by t_dec (open time < t_dec)."""
    i = np.searchsorted(ts, t_dec)  # bars with open < t_dec; the last one closed at t_dec
    cq = np.concatenate([[0.0], np.cumsum(qv)])

    def ret(k: int) -> np.ndarray:
        a, b = i - 1, i - 1 - k
        ok = b >= 0
        return np.where(ok, c[np.clip(a, 0, None)] / c[np.clip(b, 0, None)] - 1, np.nan)
    q = np.where(i >= 24, cq[i] - cq[np.clip(i - 24, 0, None)], np.nan)
    return {"ret24": ret(24), "ret168": ret(168), "qv24": q}


def build() -> None:
    reg = pd.read_parquet(R10 / "regime_daily.parquet")
    reg.index = reg.index.floor("D")
    bt = _bars("BTCUSDT")
    out = []
    coins = sorted({f.stem for part in ("design", "holdout") for f in (R10 / f"walk_intraday_{part}").glob("*.parquet")})
    for n, coin in enumerate(coins):
        parts = [pd.read_parquet(f) for part in ("design", "holdout")
                 if (f := R10 / f"walk_intraday_{part}" / f"{coin}.parquet").exists()]
        parts = [p[COLS] for p in parts if len(p)]  # a coin with no plans in a part has an empty file
        b = _bars(coin)
        if not parts or b is None:
            continue
        d = pd.concat(parts, ignore_index=True)
        t = d["t_dec"].to_numpy(np.int64)
        px = _past(*b, t)
        pb = _past(*bt, t)
        sgn = np.where(d["side"].eq("long"), 1.0, -1.0)
        f = pd.DataFrame({
            "coin": coin, "side": d["side"], "t_dec": t, "level": d["level"], "met": d["met"],
            "lvl_ob": d["level"].eq("order block").astype(np.float32),
            "lvl_sr": d["level"].isin(["support", "resistance"]).astype(np.float32),
            **{k: d[k].astype(np.float32) for k in FLAGS},
            "stop_atr": (d["L"] - d["stop"]).abs() / d["atr"],
            "pull_atr": sgn * (d["close"] - d["L"]) / d["atr"],
            "atr_pct": d["atr"] / d["close"],
            "log_stop_pct": np.log((d["L"] - d["stop"]).abs() / d["L"]),
            "perp": d["perp"].astype(np.float32),
            "hour_sin": np.sin(2 * np.pi * (t % 86400) / 86400), "hour_cos": np.cos(2 * np.pi * (t % 86400) / 86400),
            "ret24": px["ret24"], "ret168": px["ret168"], "btc_ret24": pb["ret24"], "btc_ret168": pb["ret168"],
            "log_qv24": np.log1p(px["qv24"]),
            "filled": d["filled"].astype(bool), "fill_ts": d["fill_ts"], "r1": d["prot_r1"].fillna(0.0),
            "r2": d["prot_r2"].fillna(0.0), "hold_r1": d["hold_r1"].fillna(0.0),
        })
        day = pd.to_datetime(t, unit="s", utc=True).floor("D") - pd.Timedelta(days=1)  # last closed daily bar
        rr = reg.reindex(day)
        f["btc_up"] = rr["btc_up"].astype(float).to_numpy()
        f["btc_dn"] = rr["btc_dn"].astype(float).to_numpy()
        f["breadth"] = rr["breadth"].astype(float).to_numpy()
        out.append(f)
        if n % 100 == 0:
            print(n, coin, len(f), flush=True)
    F = pd.concat(out, ignore_index=True)
    F = F[F["t_dec"] < T_END]
    F.to_parquet(FEAT)
    print("rows", len(F), "fills", int(F.filled.sum()))


# ── model ───────────────────────────────────────────────────────────────────────────────────────────────────────
class Prep:
    """Training-set fill values, 1st/99th percentile clips and z-scores (fitted on the training rows only)."""

    def __init__(self, X: pd.DataFrame):
        self.med = X.median()
        Xf = X.fillna(self.med)
        self.lo, self.hi = Xf.quantile(0.01), Xf.quantile(0.99)
        Xc = Xf.clip(self.lo, self.hi, axis=1)
        self.mu, self.sd = Xc.mean(), Xc.std().replace(0, 1.0)

    def __call__(self, X: pd.DataFrame) -> np.ndarray:
        return ((X.fillna(self.med).clip(self.lo, self.hi, axis=1) - self.mu) / self.sd).to_numpy(float)


def design(F: pd.DataFrame, model: str) -> pd.DataFrame:
    X = F[BASE].astype(float).copy()
    if model == "M2":
        for r in REGIME:
            for c in BASE:
                if c not in REGIME:
                    X[f"{c}*{r}"] = X[c] * X[r]
    return X


def logit_fit(X: np.ndarray, y: np.ndarray, lam: float = 1.0, iters: int = 25) -> np.ndarray:
    """L2 logistic regression by Newton steps; intercept unpenalised."""
    Xa = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(Xa.shape[1])
    pen = np.full(Xa.shape[1], lam)
    pen[0] = 0.0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(Xa @ w, -30, 30)))
        g = Xa.T @ (p - y) + pen * w
        H = (Xa * (p * (1 - p))[:, None]).T @ Xa + np.diag(pen)
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return w


def score(w: np.ndarray, X: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(X)), X]) @ w


def fit_side(F: pd.DataFrame, model: str, train: np.ndarray) -> tuple[Prep, np.ndarray, np.ndarray]:
    """Fit on the filled training rows; returns the prep, weights and the training-set scores (all training plans)."""
    X = design(F, model)
    prep = Prep(X[train])
    tf = train & F["filled"].to_numpy()
    w = logit_fit(prep(X[tf]), (F["r1"].to_numpy()[tf] > 0).astype(float))
    return prep, w, score(w, prep(X[train]))


def random_control(G: pd.DataFrame, pick: np.ndarray, draws: int = 1000, seed: int = 1) -> tuple[float, float]:
    """Mean R a fill of a random pick of the same number of plans from the same UTC days (same side: call per side).
    Returns (mean over draws, share of draws at or above the real pick)."""
    rng = np.random.default_rng(seed)
    day = (G["t_dec"].to_numpy() // 86400)
    r, fl = G["r1"].to_numpy(), G["filled"].to_numpy()
    real = r[pick & fl].mean()
    groups = pd.Series(np.arange(len(G))).groupby(day).apply(np.array)
    need = pd.Series(pick).groupby(day).sum()
    res = np.empty(draws)
    idx_lists = [(groups[d], int(k)) for d, k in need.items() if k > 0]
    for i in range(draws):
        sel = np.concatenate([rng.choice(ix, k, replace=False) for ix, k in idx_lists])
        f = fl[sel]
        res[i] = r[sel][f].mean() if f.any() else 0.0
    return float(res.mean()), float((res >= real).mean())


def stats(G: pd.DataFrame, pick: np.ndarray) -> dict:
    S = G[pick & G["filled"].to_numpy()]
    r1, r2 = S["r1"].to_numpy(), S["r2"].to_numpy()
    if len(S) < 2:
        return {"fills": len(S)}
    day = S["t_dec"].to_numpy() // 86400
    ds = pd.Series(r1 - r1.mean()).groupby(day).sum()
    k = len(ds)
    se = np.sqrt((ds ** 2).sum() * k / (k - 1)) / len(r1)
    wins, losses = r1[r1 > 0], -r1[r1 <= 0]
    years = (G["t_dec"].max() - G["t_dec"].min()) / 31_557_600
    return {"plans": int(pick.sum()), "fills": len(S), "fills_a_year": len(S) / max(years, 1e-9),
            "r_fill_1x": float(r1.mean()), "r_fill_2x": float(r2.mean()), "r_plan_1x": float(G["r1"][pick].mean()),
            "win": float((r1 > 0).mean()),
            "breakeven_win": float(losses.mean() / (wins.mean() + losses.mean())) if len(wins) and len(losses) else None,
            "pf": float(wins.sum() / losses.sum()) if losses.sum() > 0 else None, "day_t": float(r1.mean() / se),
            "days": k}


def validate() -> None:
    F = pd.read_parquet(FEAT)
    F = F[F["t_dec"] < T_HOLD].reset_index(drop=True)  # design guard: nothing from the holdout is loaded
    assert F["t_dec"].max() < T_HOLD
    out: dict = {}
    for side in ("long", "short"):
        G = F[F.side == side].reset_index(drop=True)
        train = (G["t_dec"] < T_VAL).to_numpy()
        val = ~train
        out[side] = {"all_val": stats(G[val].reset_index(drop=True), np.ones(val.sum(), bool))}
        for model in ("M1", "M2"):
            prep, w, s_tr = fit_side(G, model, train)
            s_val = score(w, prep(design(G[val], model)))
            for q in QS:
                cut = float(np.quantile(s_tr, 1 - q))
                pick = s_val >= cut
                Gv = G[val].reset_index(drop=True)
                st = stats(Gv, pick)
                if st.get("fills", 0) >= 2:
                    st["random_same_days_r_fill"], st["p_random_ge_real"] = random_control(Gv, pick, draws=300)
                out[side][f"{model}_q{q}"] = st
    best = []
    for side in ("long", "short"):
        for k, v in out[side].items():
            if k.startswith("M") and v.get("fills", 0) >= 1000:
                best.append((v["r_fill_1x"], side, k))
    out["choice"] = {}
    for side in ("long", "short"):
        cand = sorted([b for b in best if b[1] == side], reverse=True)
        if not cand:
            out["choice"][side] = {"pass": False, "why": "no version with 1,000 validation fills"}
            continue
        r, _, k = cand[0]
        v = out[side][k]
        ok = r >= 0.05 and r > v.get("random_same_days_r_fill", 9) and v.get("p_random_ge_real", 1) < 0.05
        out["choice"][side] = {"version": k, "r_fill_1x": r, "pass": bool(ok)}
    (OUT / "meta_validation.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out["choice"], default=float))
    for side in ("long", "short"):
        for k, v in out[side].items():
            print(side, k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()
                            if a in ("fills", "r_fill_1x", "r_fill_2x", "win", "breakeven_win", "day_t",
                                     "random_same_days_r_fill", "p_random_ge_real")})


def holdout() -> None:
    flag = OUT / "meta_holdout.json"
    if flag.exists():
        raise SystemExit("the F1 holdout look is spent (meta_holdout.json exists)")
    ch = json.loads((OUT / "meta_validation.json").read_text())["choice"]
    sides = [s for s in ("long", "short") if ch[s]["pass"]]
    if not sides:
        raise SystemExit("validation did not pass: no holdout look (PREREG F1)")
    F = pd.read_parquet(FEAT)
    out = {"choice": ch}
    for side in sides:
        model, q = ch[side]["version"].split("_q")
        G = F[F.side == side].reset_index(drop=True)
        train = (G["t_dec"] < T_HOLD).to_numpy()
        prep, w, s_tr = fit_side(G, model, train)
        H = G[~train].reset_index(drop=True)
        pick = score(w, prep(design(H, model))) >= float(np.quantile(s_tr, 1 - float(q)))
        st = stats(H, pick)
        st["random_same_days_r_fill"], st["p_random_ge_real"] = random_control(H, pick)
        S = H[pick & H["filled"].to_numpy()]
        yr = pd.to_datetime(S["t_dec"], unit="s", utc=True)
        st["by_period"] = {"2024H2": float(S["r1"][yr.dt.year == 2024].mean()),
                           "2025": float(S["r1"][yr.dt.year == 2025].mean()),
                           "2026": float(S["r1"][yr.dt.year == 2026].mean())}
        out[side] = st
    flag.write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float)[:3000])


if __name__ == "__main__":
    {"build": build, "validate": validate, "holdout": holdout}[sys.argv[1]]()
