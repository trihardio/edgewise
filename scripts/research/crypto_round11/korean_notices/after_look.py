"""Descriptive only, run AFTER the L4 look (labelled "after the look" in report.md): the -24 h to +7 d path around
holdout notices (K1, all types) and tradable events a year by type. No version is re-scored here."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knlib as L  # noqa: E402
import run_design as D  # noqa: E402


def main():
    lk = json.loads((L.OUT / "looks.json").read_text())
    assert any(x["version"] == "L4" and "finished_utc" in x for x in lk["looks"]), "run only after the L4 look"
    ev = D.load_events(holdout=True)
    p = D.path(ev, holdout=True)
    p.to_csv(L.OUT / "holdout_path_after_look.csv", index=False)
    (L.OUT / "holdout_path_after_look.json").write_text(json.dumps(D.summarize_path(p), indent=1))
    e = pd.read_csv(L.OUT / "events.csv", parse_dates=["t"])
    e = e[e.ticker.notna() & (e.t < L.BAR_END_ALL)]
    e["year"] = e.t.dt.year
    per = e.groupby(["type", "year"]).agg(events=("ticker", "size"), with_perp=("perp", lambda s: int(s.notna().sum())),
                                          tradable=("perp_exists", "sum")).reset_index()
    per.to_csv(L.OUT / "events_per_year.csv", index=False)
    print(per[per.year >= 2020].to_string(index=False))
    print(json.dumps(D.summarize_path(p))[:2500])


if __name__ == "__main__":
    main()
