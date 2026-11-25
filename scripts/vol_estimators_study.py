"""Measured numbers behind vault/10-Strategies/Concepts/Volatility Estimators.md.

Uses the six estimators in edgewise.ta.volatility as they are (close-to-close, Parkinson, Garman-Klass, Rogers-Satchell,
GK-YZ, Yang-Zhang), window n = 20.

1. Simulation with a known σ: each bar is a 2000-step random walk in log price, so high and low are near the true path
   extremes (a coarse path biases range estimators low: Rogers-Satchell under drift reads 0.86σ at 100 steps). Three
   worlds: plain (no drift, no gaps), strong drift (2σ a bar) and opening gaps (gap variance = half the intraday
   variance, so the gap is 1/3 of the total, about what IDX shows). Bias and efficiency per estimator, plus a
   discretisation check of the step count itself.
2. Real daily data, free (Binance via ccxt, IDX and SPY via Yahoo): each estimator's value at day t, as a forecast of the
   realised close-to-close volatility over days t+1..t+20. Scored with RMSE (volatility) and QLIKE (variance); every
   daily origin is used and the overlap of the 20-day targets is handled with Newey-West (19 lags) in the
   Diebold-Mariano test against close-to-close. Also: each estimator's average level against close-to-close.

    .venv/bin/python scripts/vol_estimators_study.py

Writes vault/10-Strategies/assets/concepts/volatility/numbers.json and two figures (skipped if matplotlib is missing).
Seeds are fixed; the data window is fixed (2019-01-01 to 2026-11-23), and load_ohlcv caches it in data/cache/.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from edgewise.data.market import load_ohlcv
from edgewise.ta import volatility as vol
from edgewise.ta.indicators import atr

try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:  # figures are optional; the numbers are not
    plt = None

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "vault/10-Strategies/assets/concepts/volatility"
N = 20
NAMES = list(vol.ESTIMATORS)
LABEL = {"close_to_close": "Close-to-close", "parkinson": "Parkinson", "garman_klass": "Garman-Klass",
         "rogers_satchell": "Rogers-Satchell", "gkyz": "GK-YZ", "yang_zhang": "Yang-Zhang"}

SIGMA = 0.01      # per-bar volatility of the continuous path
STEPS = 2000      # steps a simulated bar
SEG, NSEG = 1000, 40  # 40 independent price series of 1000 bars (a single 40k-bar drift path overflows exp())
WORLDS = {"plain": {"drift": 0.0, "jump_sd": 0.0},
          "drift": {"drift": 2 * SIGMA, "jump_sd": 0.0},
          "gaps": {"drift": 0.0, "jump_sd": SIGMA * math.sqrt(0.5)},
          "drift_real": {"drift": 0.15 * SIGMA, "jump_sd": 0.0}}  # median 20-day |drift|/σ measured on the real symbols
FIG_WORLDS = ("plain", "drift", "gaps")

SYMBOLS = [("BINANCE:BTCUSDT", 365), ("BINANCE:ETHUSDT", 365), ("IDX:BBCA", 242), ("IDX:BBRI", 242),
           ("IDX:TLKM", 242), ("US:SPY", 252)]
START, END = "2019-01-01", "2026-11-23"

# Rassam's TradingView chart colours (same as scripts/concept_figures.py)
BG, FG, GRID, MUTE = "#0F0F0F", "#B2B5BE", "#262626", "#787B86"
BLUE, ORANGE = "#3A8FD9", "#C77700"
if plt:
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "text.color": FG, "axes.labelcolor": FG,
        "axes.edgecolor": GRID, "xtick.color": MUTE, "ytick.color": MUTE, "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": 0.6, "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    })


# ── simulation ───────────────────────────────────────────────


def segment(rng: np.random.Generator, bars: int, drift: float, jump_sd: float, steps: int) -> pd.DataFrame:
    """One price series: open = previous close + gap, then a `steps`-step walk inside the bar."""
    path = np.cumsum(rng.normal(drift / steps, SIGMA / math.sqrt(steps), (bars, steps)), axis=1)
    gaps = rng.normal(0, jump_sd, bars) if jump_sd else np.zeros(bars)
    end = path[:, -1]
    c = math.log(100.0) + np.cumsum(gaps + end)
    o = c - end
    hi, lo = o + np.maximum(path.max(1), 0), o + np.minimum(path.min(1), 0)
    idx = pd.date_range("2020-01-01", periods=bars, freq="D")
    return pd.DataFrame(np.exp(np.c_[o, hi, lo, c]), index=idx, columns=["open", "high", "low", "close"])


def simulate_world(drift: float, jump_sd: float, seed: int) -> dict:
    """Per-bar variance estimates on non-overlapping 20-bar windows, every estimator on the same windows."""
    rng = np.random.default_rng(seed)
    rows, ranges = [], []
    for s in range(NSEG):
        df = segment(rng, SEG, drift, jump_sd, STEPS)
        ends = np.arange(N, SEG, N)  # window ends 20, 40, …: windows do not overlap
        est = {k: (f(df, N, periods_per_year=1).to_numpy()[ends] / 100) ** 2 for k, f in vol.ESTIMATORS.items()}
        rows.append(pd.DataFrame(est).assign(block=s * 10 // NSEG))
        ranges.append(np.log(df["high"] / df["low"]).to_numpy())
    est = pd.concat(rows, ignore_index=True)
    truth = SIGMA**2 + jump_sd**2  # close-to-close variance a bar (drift does not add variance)
    out = {"windows": len(est), "true_sigma_pct": round(math.sqrt(truth) * 100, 4)}
    for k in NAMES:
        e = est[k]
        mse = ((e - truth) ** 2).mean()
        eff_blocks = np.array([b["close_to_close"].var() / b[k].var() for _, b in est.groupby("block")])
        out[k] = {
            "vol_ratio": round(float(np.sqrt(e).mean() / math.sqrt(truth)), 3),   # mean σ̂ / σ
            "var_ratio": round(float(e.mean() / truth), 3),                       # mean σ̂² / σ²
            "efficiency": round(float(est["close_to_close"].var() / e.var()), 2),  # var(σ̂²_cc) / var(σ̂²)
            "efficiency_se": round(float(eff_blocks.std() / math.sqrt(len(eff_blocks))), 2),
            "mse_efficiency": round(float(((est["close_to_close"] - truth) ** 2).mean() / mse), 2),
        }
    out["mean_range_over_sigma"] = round(float(np.concatenate(ranges).mean() / SIGMA), 3)
    return out


def discretisation(seed: int = 11) -> dict:
    """Range estimators read the sampled path's extremes; fewer steps, lower highs and higher lows."""
    out = {}
    for steps in (100, 400, 2000, 6400):
        rng = np.random.default_rng(seed)
        drifted = pd.concat([segment(rng, SEG, 2 * SIGMA, 0.0, steps).reset_index(drop=True) for _ in range(4)])
        plain = pd.concat([segment(rng, SEG, 0.0, 0.0, steps).reset_index(drop=True) for _ in range(4)])
        hl = np.log(plain["high"] / plain["low"])
        out[str(steps)] = {
            "rogers_satchell_drift_vol_ratio": round(float(np.sqrt(vol.rs_variance(drifted).mean()) / SIGMA), 3),
            "parkinson_plain_vol_ratio": round(float(np.sqrt((hl**2).mean() / (4 * vol.LN2)) / SIGMA), 3),
        }
    return out


# ── real data ────────────────────────────────────────────────


def load(symbol: str) -> tuple[pd.DataFrame, dict]:
    df = load_ohlcv(symbol, "1d", start=START, end=END)
    flat = (df["volume"] == 0) & (df["high"] == df["low"])  # Yahoo fills IDX holidays with flat zero-volume bars
    df = df[~flat].copy()
    hi, lo = df[["open", "high", "close"]].max(axis=1), df[["open", "low", "close"]].min(axis=1)
    repaired = int(((hi / df["high"] - 1 > 1e-6) | (1 - lo / df["low"] > 1e-6)).sum())  # beyond float rounding
    df["high"], df["low"] = hi, lo  # a high below the open or close would break the range formulas
    return df, {"from": f"{df.index[0]:%Y-%m-%d}", "to": f"{df.index[-1]:%Y-%m-%d}", "bars": len(df),
                "dropped_flat_zero_volume": int(flat.sum()), "repaired_high_low": repaired}


def target_variance(close: pd.Series, ppy: float) -> pd.Series:
    """Annualised realised variance (zero mean) of the returns t+1..t+N, placed at day t: the thing to forecast."""
    r = np.log(close).diff()
    return ppy * (r**2).rolling(N).mean().shift(-N)


def nw_t(d: np.ndarray, lags: int = N - 1) -> float:
    """t-stat of the mean with a Newey-West (Bartlett) variance: the 20-day targets overlap."""
    u = d - d.mean()
    s = u @ u / len(u)
    for k in range(1, lags + 1):
        s += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) / len(u)
    return float(d.mean() / math.sqrt(s / len(u)))


def forecast(symbol: str, ppy: float) -> tuple[dict, pd.DataFrame]:
    df, info = load(symbol)
    est = pd.DataFrame({k: f(df, N, periods_per_year=ppy) for k, f in vol.ESTIMATORS.items()})
    y_var = target_variance(df["close"], ppy)
    ok = est.notna().all(axis=1) & (est > 0).all(axis=1) & y_var.notna()
    f_var, yv = (est[ok] / 100) ** 2, y_var[ok]
    r = np.log(df["close"]).diff()
    gap = np.log(df["open"] / df["close"].shift(1))
    drift_ratio = (r.rolling(N).mean().abs() / r.rolling(N).std()).median()
    body = np.log(df["close"] / df["open"])
    o, h, lo, c = (df[k] for k in ("open", "high", "low", "close"))
    atr_rel = atr(df, 14) / df["close"]
    daily_sd = est["close_to_close"] / 100 / math.sqrt(ppy)
    res = {**info, "periods_per_year": ppy, "forecast_origins": int(ok.sum()),
           "independent_20d_windows": int(ok.sum()) // N,
           "overnight_share_of_variance": round(float(gap.var() / r.var()), 3),
           "corr_gap_body": round(float(gap.corr(body)), 3),
           "gap_plus_body_var_over_cc_var": round(float((gap.var() + body.var()) / r.var()), 3),
           # Rogers-Satchell is exactly 0 when the bar opens at one extreme and closes at the other (or o = c = h or l)
           "rs_zero_share": round(float((vol.rs_variance(df).abs() < 1e-12).mean()), 3),
           "open_high_close_low_or_reverse_share": round(float((((o == h) & (c == lo)) | ((o == lo) & (c == h))).mean()), 3),
           "median_abs_drift_over_sigma_20d": round(float(drift_ratio), 3),
           "atr14_over_daily_sigma_median": round(float((atr_rel / daily_sd).median()), 3),
           "estimators": {}}
    cc_level = est.loc[ok, "close_to_close"].mean()
    loss = {}
    for k in NAMES:
        fv, fvol, yvol = f_var[k], np.sqrt(f_var[k]) * 100, np.sqrt(yv) * 100
        ratio = yv / fv
        loss[k] = {"qlike": (ratio - np.log(ratio) - 1).to_numpy(), "se": ((fvol - yvol) ** 2).to_numpy()}
        res["estimators"][k] = {
            "level_vs_cc": round(float(est.loc[ok, k].mean() / cc_level), 3),
            "mean_ann_vol_pct": round(float(est.loc[ok, k].mean()), 1),
            "rmse_vol_pts": round(float(np.sqrt(loss[k]["se"].mean())), 2),
            "qlike": round(float(loss[k]["qlike"].mean()), 4),
            "mz_r2": round(float(np.corrcoef(fvol, yvol)[0, 1] ** 2), 3),
        }
    for k in NAMES[1:]:  # positive t = the estimator's loss is lower than close-to-close's
        res["estimators"][k]["dm_t_qlike_vs_cc"] = round(nw_t(loss["close_to_close"]["qlike"] - loss[k]["qlike"]), 2)
        res["estimators"][k]["dm_t_se_vs_cc"] = round(nw_t(loss["close_to_close"]["se"] - loss[k]["se"]), 2)
    e = res["estimators"]
    res["rank_qlike"] = sorted(NAMES, key=lambda k: e[k]["qlike"])
    res["rank_rmse"] = sorted(NAMES, key=lambda k: e[k]["rmse_vol_pts"])
    rs0 = vol.rs_variance(df).abs() < 1e-12
    if rs0.any():  # the biggest day Rogers-Satchell (and most of Yang-Zhang) cannot see
        day = r[rs0].abs().idxmax()
        res["largest_rs_zero_day"] = {"date": f"{day:%Y-%m-%d}", "return_pct": round(float(r[day] * 100), 1),
                                      **{k: float(df.loc[day, k]) for k in ("open", "high", "low", "close")}}
    gap_yz = (est["yang_zhang"] - est["close_to_close"]).dropna()
    for name, day in (("yz_most_above_cc", gap_yz.idxmax()), ("cc_most_above_yz", gap_yz.idxmin())):
        res[name] = {"date": f"{day:%Y-%m-%d}", "yang_zhang": round(float(est.loc[day, "yang_zhang"]), 1),
                     "close_to_close": round(float(est.loc[day, "close_to_close"]), 1)}
    return res, est


# ── figures ──────────────────────────────────────────────────


def save(fig, name: str) -> str:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return f"volatility/{name}"


def fig_simulation(sim: dict) -> str:
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.4), sharey=True)
    titles = {"plain": "No drift, no gaps", "drift": "Strong drift (2σ a bar)", "gaps": "Opening gaps (1/3 of variance)"}
    y = np.arange(len(NAMES))[::-1]
    for j, w in enumerate(FIG_WORLDS):
        for i, (key, xlabel, ref) in enumerate((("vol_ratio", "mean estimate ÷ true σ", 1.0),
                                                ("mse_efficiency", "efficiency: MSE(close-to-close) ÷ MSE(estimator)", 1.0))):
            ax = axes[i, j]
            vals = [sim[w][k][key] for k in NAMES]
            ax.barh(y, vals, color=[MUTE] + [BLUE] * 5, height=0.6)
            ax.axvline(ref, color=FG, lw=0.8, ls=":")
            for yy, v in zip(y, vals):
                ax.text(v, yy, f" {v:.2f}", va="center", fontsize=8)
            ax.set_yticks(y, [LABEL[k] for k in NAMES])
            ax.set_xlabel(xlabel, fontsize=8)
            ax.set_xlim(0, max(vals) * 1.25)
            if i == 0:
                ax.set_title(titles[w])
    fig.text(0.01, -0.02, f"Simulated: {NSEG}×{SEG} bars a world, {STEPS} steps a bar, window n = {N}, "
             f"{sim['plain']['windows']} non-overlapping windows. Truth includes the gap in the gap world.",
             color=MUTE, fontsize=7.5, ha="left", va="top")
    fig.tight_layout()
    return save(fig, "estimators-simulation.png")


def fig_series(symbol: str, est: pd.DataFrame) -> str:
    last = est[est.index >= est.index[-1] - pd.Timedelta(days=730)]
    style = {"close_to_close": (FG, "-", 1.6), "yang_zhang": (BLUE, "-", 1.2), "gkyz": (BLUE, "--", 1.0),
             "parkinson": (ORANGE, "-", 1.2), "garman_klass": (ORANGE, "--", 1.0), "rogers_satchell": (ORANGE, ":", 1.2)}
    fig, ax = plt.subplots(figsize=(12, 4.8))
    for k in NAMES:
        c, ls, lw = style[k]
        ax.plot(last.index, last[k], color=c, ls=ls, lw=lw, label=LABEL[k])
    ax.set_ylabel("annualised volatility, % (242 days)")
    ax.set_title(f"{symbol} daily: six estimators, n = {N}, last two years")
    ax.legend(ncol=6, loc="upper left", fontsize=8)
    fig.text(0.01, -0.02, "Blue reads the overnight gap (open vs previous close); orange reads only the bar's own range. "
             "Data: Yahoo Finance daily, dividend-adjusted.", color=MUTE, fontsize=7.5, ha="left", va="top")
    return save(fig, f"estimators-{symbol.replace(':', '-').lower()}.png")


# ── self-checks and main ─────────────────────────────────────


def self_check() -> None:
    k = vol.yz_k(N)
    assert abs(k - 0.34 / (1.34 + 21 / 19)) < 1e-12
    c = pd.Series(np.exp(np.cumsum(np.random.default_rng(0).normal(0, 0.01, 60))))
    t, r = target_variance(c, 1), np.log(c).diff()
    assert abs(t.iloc[10] - (r.iloc[11:31] ** 2).mean()) < 1e-15  # day 10's target = returns 11..30 only
    assert t.iloc[-N:].isna().all()  # no target without N future returns


def main() -> None:
    self_check()
    nums: dict = {"window_n": N, "generated_by": "scripts/vol_estimators_study.py"}
    sim = {w: simulate_world(**p, seed=i + 1) for i, (w, p) in enumerate(WORLDS.items())}
    for k in NAMES:  # sanity: in the plain world every estimator finds σ (within discretisation, a few %)
        assert abs(sim["plain"][k]["var_ratio"] - 1) < 0.06, (k, sim["plain"][k])
    nums["simulation"] = {"steps_per_bar": STEPS, "bars_per_world": NSEG * SEG, "sigma_per_bar": SIGMA,
                          "drift_per_bar": WORLDS["drift"]["drift"], "gap_sd": round(WORLDS["gaps"]["jump_sd"], 6),
                          "brownian_expected_range_over_sigma": round(math.sqrt(8 / math.pi), 3), **sim}
    nums["discretisation"] = discretisation()
    real, series = {}, {}
    for sym, ppy in SYMBOLS:
        real[sym], series[sym] = forecast(sym, ppy)
        print(sym, "QLIKE rank:", real[sym]["rank_qlike"])
    nums["real"] = real
    ranks = {k: float(np.mean([real[s]["rank_qlike"].index(k) + 1 for s in real])) for k in NAMES}
    nums["mean_rank_qlike"] = dict(sorted(ranks.items(), key=lambda kv: kv[1]))
    if plt:
        nums["figures"] = [fig_simulation(sim), fig_series("IDX:BBCA", series["IDX:BBCA"])]
    else:
        nums["figures"] = "skipped: matplotlib not installed"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "numbers.json").write_text(json.dumps(nums, indent=1) + "\n")
    print(json.dumps(nums, indent=1))


if __name__ == "__main__":
    main()
