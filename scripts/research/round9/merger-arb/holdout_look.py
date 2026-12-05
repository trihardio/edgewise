"""THE ONE LOOK at the holdout (statement announced before 2018-01-01, i.e. 2015-2017). It computes the same table as event_study.py.
It refuses to run unless the main session passes --i-am-the-main-session. Builders must never run it. The design rules are frozen in study_lib.py.
usage: .venv/bin/python scripts/research/round9/merger-arb/holdout_look.py --i-am-the-main-session
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--i-am-the-main-session", action="store_true"); a = ap.parse_args()
    if not a.i_am_the_main_session:
        sys.exit("refused: the holdout (2015-2017) is read once, by the main session, with --i-am-the-main-session")
    import study_lib as L, event_study as E
    ev = E.load_events("holdout")
    need = ev.dropna(subset=["offer_price", "period_end"])
    print("holdout events", len(ev), "| with price and period end", len(need))
    idx_bars, yh_bars = E.bars_for(need.ticker, "2014-10-01")
    need = need.assign(stmt_date=need.eff_stmt)
    res = L.run(need, idx_bars, yh_bars)
    for c in ("stmt_basis", "type", "confidence", "acquirer", "target", "era"):
        res[c] = need[c].values
    E.report(ev, res, "holdout")

if __name__ == "__main__":
    main()
