"""VIX regime: the Cboe volatility family from Yahoo's daily closes, and what each VIX level has meant for the S&P 500.

Everything is measured on the full daily history (VIX from 1990), see the vault notes "VIX" and "Itô's Lemma":
- implied 1-day move = VIX / sqrt(252) (Cboe's "VIX implied 1D % chg");
- variance risk premium = VIX minus the S&P 500's realised volatility over the NEXT 21 sessions (close to close,
  annualised); positive means options priced more movement than came;
- handle table: S&P 500 outcomes over the next 21 sessions grouped by the VIX handle on the day. Windows overlap, so
  the day counts overstate the independent samples (a 35+ spell of 3 weeks is ~15 overlapping rows).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from lemma.quant.data import closes

FAMILY = {"VIX": "^VIX", "VIX9D": "^VIX9D", "VIX1D": "^VIX1D", "VIX3M": "^VIX3M", "VVIX": "^VVIX", "VXN": "^VXN",
          "SKEW": "^SKEW"}
# handle (whole-number VIX) buckets; the moods are the common cheat-sheet words, the numbers beside them are measured
HANDLES = [(-1, 11, "<12", "Very calm"), (11, 15, "12-15", "Ultra-calm"), (15, 19, "16-19", "Mild concern"),
           (19, 25, "20-25", "Alert zone"), (25, 35, "26-35", "High anxiety"), (35, 999, "35+", "Panic")]
NEEDED = ("VIX", "VIX3M", "VXN")  # without the other four every panel still draws
H = 21  # sessions ahead: about one month, the VIX horizon
CHART_DAYS = 504  # two years of daily points on the charts


def handle(v: float) -> tuple[str, str]:
    f = int(np.floor(v))
    return next((lab, mood) for lo, hi, lab, mood in HANDLES if lo < f <= hi)


def _pts(s: pd.Series) -> list[list[float]]:
    s = s.dropna().iloc[-CHART_DAYS:]
    return [[int(t.timestamp()), round(float(v), 3)] for t, v in s.items()]


def stats(vix: pd.Series, spx: pd.Series) -> dict[str, Any]:
    """The measured tables. Pure function of two close series (tested in tests/test_quant_vix.py)."""
    b = pd.concat([vix, spx], axis=1, keys=["v", "s"]).dropna()
    r = np.log(b["s"]).diff()
    rv_next = r.rolling(H).std().shift(-H) * np.sqrt(252) * 100
    fwd = (b["s"].shift(-H) / b["s"] - 1) * 100
    dv = b["v"].shift(-H) - b["v"]
    nxt = r.shift(-1).abs() * 100
    implied = b["v"] / np.sqrt(252)
    lab = pd.cut(np.floor(b["v"]), [lo for lo, *_ in HANDLES] + [HANDLES[-1][1]], labels=[h[2] for h in HANDLES])
    t = pd.DataFrame({"h": lab, "rv": rv_next, "fwd": fwd, "dv": dv}).dropna()
    rows = []
    for _, _, name, mood in HANDLES:
        x = t[t["h"] == name]
        if not len(x):
            continue
        rows.append({"handle": name, "mood": mood, "days": len(x), "share": len(x) / len(t),
                     "rv_next": float(x["rv"].mean()), "ret_median": float(x["fwd"].median()),
                     "p_down": float((x["fwd"] < 0).mean()), "ret_p5": float(x["fwd"].quantile(0.05)),
                     "vix_change": float(x["dv"].mean())})
    k = rv_next.notna()
    m = nxt.notna()
    up, dn = (r > 0) & (b["v"].diff() > 0), (r < 0) & (b["v"].diff() < 0)
    moved = (r != 0) & (b["v"].diff() != 0) & r.notna()
    return {
        "since": b.index[0].date().isoformat(), "handles": rows,
        "vrp_mean": float((b["v"] - rv_next)[k].mean()), "vix_above_rv": float((b["v"] > rv_next)[k].mean()),
        "corr_future_rv": float(b["v"][k].corr(rv_next[k])),
        "corr_past_rv": float(b["v"][k].corr((r.rolling(H).std() * np.sqrt(252) * 100)[k])),
        "inside_1sd": float((nxt[m] < implied[m]).mean()), "inside_2sd": float((nxt[m] < 2 * implied[m]).mean()),
        "same_direction": float((up | dn)[moved].mean()),
        "vrp_series": _pts((b["v"] - rv_next)[k]),
    }


def _family() -> dict[str, pd.Series]:
    fam = {}
    for k, y in FAMILY.items():
        try:
            fam[k] = closes(y)
        except Exception:  # one index Yahoo drops must not blank the rest
            if k in NEEDED:
                raise
    return fam


def build() -> dict[str, Any]:
    fam = _family()
    spx, ndx = closes("^GSPC"), closes("^NDX")
    now = {k: {"value": float(s.iloc[-1]), "date": s.index[-1].date().isoformat(),
               "change": float(s.iloc[-1] - s.iloc[-2])} for k, s in fam.items() if len(s) > 1}
    v = now["VIX"]["value"]
    lab, mood = handle(v)
    rv_past = np.log(spx).diff().rolling(H).std() * np.sqrt(252) * 100
    ts = (fam["VIX"] / fam["VIX3M"]).dropna()
    s = stats(fam["VIX"], spx)
    return {
        "now": now, "handle": lab, "mood": mood,
        "term_ratio": float(ts.iloc[-1]), "term_backwardation_share": float((ts > 1).mean()),
        "rv21": float(rv_past.iloc[-1]),
        "implied_move": {"spx": float(spx.iloc[-1] * v / 100 / np.sqrt(252)), "spx_pct": v / np.sqrt(252),
                         "ndx": float(ndx.iloc[-1] * now["VXN"]["value"] / 100 / np.sqrt(252)),
                         "ndx_pct": now["VXN"]["value"] / np.sqrt(252)},
        "series": {"VIX": _pts(fam["VIX"]), "VIX3M": _pts(fam["VIX3M"]), "VVIX": _pts(fam["VVIX"]) if "VVIX" in fam else [],
                   "RV21": _pts(rv_past), "TERM": _pts(ts)},
        "stats": s, "source": "Cboe indices via Yahoo daily closes",
    }
