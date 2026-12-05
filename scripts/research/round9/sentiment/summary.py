"""Write summary.md from the csv tables that evidence.py saved, plus today's panel reading."""
# ruff: noqa: ISC004  (the verdict bullets are long strings split over lines)

import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
from edgewise.quant import sentiment as S
from edgewise.quant.data import closes

OUT = Path(__file__).resolve().parents[4] / "data" / "results" / "research" / "round9" / "sentiment"


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if (isinstance(v, float) and pd.isna(v)) else (f"{v:.1f}" if isinstance(v, float) else str(v)) for v in r) + " |")
    return "\n".join(lines)


def main() -> None:
    today = S.percentiles()
    rows = pd.DataFrame(today["rows"])[["key", "value", "unit", "pct_now", "pct_1m", "pct_3m", "since", "asof"]]
    rows.to_csv(OUT / "today.csv", index=False)
    shock = {k: S.vol_shock(closes(y)) for k, y in (("S&P 500", "^GSPC"), ("IHSG", "^JKSE"))}
    ter = pd.read_csv(OUT / "tercile_returns.csv")
    sp = pd.read_csv(OUT / "spearman.csv")
    a = sp[sp.period == "All"]
    out = [f"# Sentiment percentiles, CPI/PPI and vol shock: evidence (round 9, built {today['asof']})", "",
           "Month-end signals 2007-12 to 2026-10, non-overlapping. Tercile cuts from 2007-2018 only; 2019-2026 is the out-of-sample look.",
           "Method and definitions: docstrings of `src/edgewise/quant/sentiment.py` and `scripts/research/round9/sentiment/evidence.py`.", "",
           "## Today's panel (percentile, 100 = most risk-on)", "", md(rows.round(1)), "", "## Vol shock now", ""]
    for k, v in shock.items():
        out.append(f"- {k}: 21d realised vol {v['rv']:.1f}%, 252d mean {v['mean']:.1f}%, shock line {v['line']:.1f}% "
                   f"(z {v['z']:.1f}), above line: {v['above']}; last episode start {v['episodes'][-1]}.")
    out += ["", "## Tercile returns, Average signal (forward return %, mean / median / % positive)", ""]
    for hor in ("1m", "3m"):
        x = ter[(ter.signal == "avg") & (ter.horizon == hor) & (ter.period != "All")].copy()
        x["mean / median / %pos"] = [f"{m:.1f} / {d:.1f} / {p:.0f}" for m, d, p in zip(x["mean"], x["median"], x["pct_pos"], strict=True)]
        out += [f"### {hor}", md(x[["market", "period", "tercile", "n", "mean / median / %pos"]]), ""]
    cnt = int(((a.ci_lo > 0) | (a.ci_hi < 0)).sum())
    out += ["## Spearman rho (signal vs forward return), all rows", "",
            (f"{len(a)} tests (row x horizon x market); 95% interval excludes 0 in {cnt}. "
             f"By chance about {0.05 * len(a):.0f} would. Rows with the interval excluding 0:"), "",
            md(a[(a.ci_lo > 0) | (a.ci_hi < 0)][["signal", "horizon", "market", "n", "rho", "ci_lo", "ci_hi"]].round(2)), "",
            "Average signal, three periods:", "",
            md(sp[sp.signal == "avg"][["horizon", "market", "period", "n", "rho", "ci_lo", "ci_hi"]].round(2)), "",
            "Full table: `spearman.csv`; terciles for every row: `tercile_returns.csv`.", ""]
    st = pd.read_csv(OUT / "inflation_state_returns.csv")
    x = st[(st.state == "core_accel") & (st.horizon == "1m")].round(1)
    out += ["## Core CPI accelerating vs cooling, next 1 month", "", md(x[["market", "period", "group", "n", "mean", "median", "pct_pos"]]), "",
            "## CPI release day: surprise = m/m minus mean of prior 3 months (no consensus is free)", ""]
    rc = pd.read_csv(OUT / "release_day_spearman.csv")
    out += [md(rc[rc.period == "All"].round(2)[["surprise", "reaction", "n", "rho", "ci_lo", "ci_hi", "hot_minus_cool_pct", "welch_t"]]), ""]
    vs = pd.read_csv(OUT / "vol_shock_returns.csv")
    vs = vs[vs.period.isin(["IS 2007-2018", "OOS 2019-2026"])].round(1)
    out += ["## Vol-shock episode starts: forward return % after 21 / 63 sessions", "",
            md(vs[["episodes_on", "market", "sessions_ahead", "period", "n", "mean", "median", "pct_pos", "all_days_mean", "all_days_pct_pos"]]), ""]
    out += ["## Verdict (written 2026-12-05 from the tables above; rerun evidence.py before trusting it later)", "",
            "- The panel describes the present (what is crowded, stressed or calm). It does not forecast the next 1 to 3 months.",
            f"- {len(a)} tests, {cnt} with a 95% interval that excludes 0, about {0.05 * len(a):.0f} expected by chance. "
            "No row has an in-sample interval that excludes 0 AND an out-of-sample estimate of the same sign. "
            "In-sample and out-of-sample signs agree in only 57% of tests (a coin flip is 50%).",
            "- The one interval that excludes 0 is the contrarian direction: a high VIX percentile (risk-off) before better "
            "3-month S&P 500 returns (rho -0.31, n=74). Direction only, too small to trade; the Average tercile table shows the "
            "same lean (risk-off tercile no worse than risk-on) in both periods.",
            "- Vol-shock episode starts: no better than all days after 21 or 63 sessions, n=24 (S&P) and 21 (IHSG) since 2007.",
            "- CPI release day: no reaction beyond noise; the placebo (Jakarta session that closes before the release) is "
            "significant in-sample for the headline surprise, which shows the false-positive rate of this kind of test.",
            "- Limits: PPI final demand has no point-in-time history before 2014-01 (its rows are tested 2014 on, in-sample "
            "= 2014-2018 only); CPI October 2025 was never published; FRED holds 3 years of the high-yield spread so that row "
            "is shown and not tested; tercile groups of 3-month returns hold 6 to 16 observations.", ""]
    (OUT / "summary.md").write_text("\n".join(out) + "\n")
    print("written", OUT / "summary.md")


if __name__ == "__main__":
    main()
