"""Write OUT/report.md from the search logs (versions.jsonl, validation.jsonl, val_summary.json, quality.json,
engine_check results passed on the command line as JSON lines in OUT/engine_check_summary.jsonl)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

CHECKS = ["random_any>=95", "random_same>=95", "t>=2.5", "each_year>0", "steps>0", "wo3coins>0", "wo3months>0",
          "2x>0", "beats_twin"]


def f(x, k=3, pct=False):
    if x is None or x != x:
        return "-"
    return f"{100 * x:.0f}%" if pct else f"{x:+.{k}f}" if isinstance(x, float) else str(x)


def row(rec: dict) -> str:
    v, t, tw = rec.get("val", {}), rec.get("train", {}), rec.get("twin_val", {})
    rnd, dm = rec.get("random", {}), rec.get("demo_val") or {}
    steps = rec.get("steps") or {}
    smin = min(((r, k) for k, (r, _) in steps.items() if r == r), default=(None, None))
    yrs = v.get("years", {})
    fails = [k for k in CHECKS if not (rec.get("checks") or {}).get(k, False)]
    return (f"| {rec['id']} | {t.get('n')} / {f(t.get('r'))} / {f(t.get('t'), 2)} | {v.get('n')} | {f(v.get('r'))} | "
            f"{f(v.get('win'), pct=True)} vs {f(v.get('be_win'), pct=True)} | {v.get('per_year')} | "
            f"{dm.get('return_pct')}% / {dm.get('max_drawdown_pct')}% | {f(v.get('pct'), 2)}% | {f(v.get('t'), 2)} | "
            f"{f(rnd.get('any_day'), pct=True)} / {f(rnd.get('same_day'), pct=True)} | {tw.get('n')} / {f(tw.get('r'))} | "
            f"{f(smin[0])} ({smin[1]}) | {f(v.get('r_wo3coins'))} | {f(v.get('r_wo3months'))} | {f(rec.get('val_2x'))} | "
            f"{', '.join(f'{y}: {n} / {f(r)}' for y, (n, r) in sorted(yrs.items()))} | {', '.join(fails) or 'none'} |")


HEAD = ("| version | train n / R / t | val n | val R | win vs break-even | trades/yr | demo return / max DD | "
        "avg net % | t by day | random any / same | plain twin n / R | worst step (which) | w/o best 3 coins | "
        "w/o best 3 months | 2x costs | per year n / R | failed checks |\n" + "|---" * 17 + "|")


METHOD = (Path(__file__).resolve().parent / "report_method.txt")


def main() -> None:
    V = [json.loads(x) for x in open(lib.OUT / "versions.jsonl")]
    R = [json.loads(x) for x in open(lib.OUT / "validation.jsonl")]
    S = json.loads((lib.OUT / "val_summary.json").read_text())
    Fn = json.loads((lib.OUT / "funnel.json").read_text())
    Q = json.loads((lib.OUT / "quality.json").read_text())
    verdict = (lib.OUT / "verdict.txt").read_text() if (lib.OUT / "verdict.txt").exists() else ""
    rec = [json.loads(x) for x in open(lib.OUT / "versions_recheck.jsonl")] if (lib.OUT / "versions_recheck.jsonl").exists() else []
    out = ["# Pump round 1, whale search (P1-P3): report", "",
           f"Versions scored: **{len(V)}** ({sum('-plain-' not in r['id'] for r in V)} flow versions + "
           f"{sum('-plain-' in r['id'] for r in V)} plain twins), failures included (versions.jsonl). Training "
           f"survivors: {S['survivors']} after the 2x recheck ({len(rec)} dropped by it). Validated: {S['validated']} "
           f"(survivors + each idea's best training version). Passed every check: {len(S['passed_all'])}. "
           f"Finalists: {', '.join(S['finalists']) or 'none'}.", "", verdict, "", METHOD.read_text(), "",
           "## Training funnel", "", "| idea | flow versions | >= 30 trades | and R > 0 | and t >= 2 | and beat twin by 0.05R |"
           " passed training bar | max training trades | plain twins' training R (min / max) | twin training trades |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for k in ("P1", "P2", "P3"):
        f_ = Fn[k]
        out.append(f"| {k} | {f_['flow_versions']} | {f_['n>=30']} | {f_['n>=30 & r>0']} | {f_['n>=30 & t>=2']} | "
                   f"{f_['n>=30 & beat twin']} | {f_['pass_train']} | {f_['max_train_n']} | "
                   f"{f_['twin_train_r_min_max'][0]:+.3f} / {f_['twin_train_r_min_max'][1]:+.3f} | {f_['twin_train_n']} |")
    out += ["", "## Validation (2023-05-01 .. 2024-06-30): every validated version", "",
            "R = net R a trade (real funding). Steps, coins, months, 2x and years are validation mean R. Random = share "
            "of 200 draws whose mean R is below the version's (any day / same day).", "", HEAD]
    out += [row(r) for r in sorted(R, key=lambda r: -(r.get("val", {}).get("t") or -9))]
    out += ["", "## Data quality", "",
            f"- Metrics files requested: {sum(Q['requested_by_year'].values())} coin-days in the final list "
            f"(17,412 requests over two passes, cap 60,000); days with rows {Q['days_with_rows']}; HTTP 404 (no file) "
            f"{sum(Q['missing_by_year'].values())}, by year {Q['missing_by_year']}. Of the coin-days requested, only BTCUSDT "
            "had files before 2021-12 (first 2021-01-28); every other coin's files start 2021-12-01 or later.",
            f"- Days with fewer than 280 of 288 rows: {Q['days_under_280_rows']}.",
            f"- NaN or <= 0 readings by year (rows {Q['rows_by_year']}): {Q['bad_by_year']}. The top-trader ratios "
            "(position and account) are empty for most of 2022 (share of rows by quarter: 2022-Q1 96.5%, Q2 62.7%, Q3 99.1%, Q4 92.9%; 0-1.4% in every other quarter), "
            "so whale readings in training exist only for 2021-12, part of 2022-Q2 and 2023-Q1. OI and the retail "
            "ratio are complete from 2021-12.",
            f"- Event coverage (all three 24 h readings at the event bar), n / with readings / with funding: {Q['coverage']}",
            ""]
    (lib.OUT / "report.md").write_text("\n".join(out) + "\n")
    print(len("\n".join(out)))


if __name__ == "__main__":
    main()
