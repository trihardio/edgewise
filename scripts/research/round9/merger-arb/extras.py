"""Step 4: counts that go beside the event study (design set only): list coverage by year, how often the price sat above the offer, suspensions, fields missing.
usage: python extras.py   (after build_events.py and event_study.py; reads the design outputs only)"""
from __future__ import annotations
import re, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import event_study as E, study_lib as L

OUT = E.OUT

def main() -> None:
    ev = pd.read_csv(OUT / "events.csv")
    ev["eff"] = pd.to_datetime(ev.stmt_date.fillna(ev.stmt_date_derived), errors="coerce")
    ev["year"] = ev.eff.dt.year
    # holdout rows (statement before 2018-01-01) are counted only; their fields and returns are not looked at
    print("holdout events (count only):", int((ev.eff < L.DESIGN_START).sum()))
    ev = ev[ev.eff >= L.DESIGN_START].copy()
    cov = ev.assign(has_price=ev.offer_price.notna(), has_period=ev.period_end.notna(), has_payment=ev.payment_date.notna(), has_outcome=ev.outcome.notna(),
                    has_first=ev.first_disclosed.notna(), has_stmt_confirmed=ev.stmt_date.notna())
    t = cov.groupby(["year", "type"]).agg(events=("ticker", "size"), price=("has_price", "sum"), period=("has_period", "sum"), payment=("has_payment", "sum"),
                                         outcome=("has_outcome", "sum"), stmt_confirmed=("has_stmt_confirmed", "sum")).reset_index()
    t.to_csv(OUT / "coverage_by_year_type.csv", index=False)
    print(t.to_string(index=False))
    print("undated events:", int(ev.eff.isna().sum()))
    # suspension notices near each idx-era event are counted inside events.csv notes by build_events.py
    s = ev[ev.notes.fillna("").str.contains("suspension notices near the offer")].copy()
    s["susp"] = s.notes.str.extract(r"suspension notices near the offer: (\d+)").astype(int)
    print("idx-era events:", len(s), "| with >=1 suspension notice in [-30d, +30d]:", int((s.susp > 0).sum()), "|", ", ".join(s[s.susp > 0].ticker))
    # trading halts seen in the price file: >= 3 zero-volume sessions in a row between the statement and the period end + 12 days (IDX bars, 2020+). The announcement scrape had no suspension keyword, so the notice count above is not evidence.
    d = pd.read_csv(OUT / "event_returns_design.csv")
    halts = []
    for _, r in ev[(ev.eff >= max(L.DESIGN_START, pd.Timestamp("2020-01-02"))) & ev.period_end.notna()].iterrows():
        f = OUT / "bars_cache" / "idx" / f"{r.ticker}.csv"
        if not f.exists(): continue
        b = pd.read_csv(f, parse_dates=["Date"]).set_index("Date")
        w = b[(b.index > r.eff) & (b.index <= pd.Timestamp(r.period_end) + pd.Timedelta(days=12))]
        z = (w.Volume == 0).astype(int); run = z.groupby((z == 0).cumsum()).cumsum().max() if len(z) else 0
        halts.append((r.ticker, str(r.eff.date()), int(run), int(z.sum())))
    h = pd.DataFrame(halts, columns=["ticker", "stmt", "longest_zero_volume_run", "zero_volume_sessions"])
    h.to_csv(OUT / "halt_proxy_design.csv", index=False)
    print("idx-bar events checked:", len(h), "| with a >=3-session zero-volume run:", int((h.longest_zero_volume_run >= 3).sum()), "|", ", ".join(h[h.longest_zero_volume_run >= 3].ticker))
    print("design status counts:", d.status.value_counts().to_dict())

if __name__ == "__main__":
    main()
