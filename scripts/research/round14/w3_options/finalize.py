"""Finalist checks (after `run.py score all`): regime cells, years, bear episodes, validation episodes, engine M vs
engine P on matched Fridays, regime-k sensitivity, the pass rule verdict, the worst trades. Writes out/fin_*.csv and
out/fin_summary.txt. Run: .venv/bin/python -I finalize.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import run  # noqa: E402
from common import HERE, OUT  # noqa: E402

FIN = ["V36", "V21", "V22"]
STUB = ("bear", "2026-12-04", "2026-12-11")


def episodes() -> pd.DataFrame:
    e = pd.read_csv(HERE.parent / "episodes.csv")
    e = e[e.market == "crypto"][["regime", "first", "last"]]
    e = pd.concat([e, pd.DataFrame([dict(zip(["regime", "first", "last"], STUB))])], ignore_index=True)
    e["first"] = pd.to_datetime(e["first"]).dt.tz_localize("UTC")
    e["last"] = pd.to_datetime(e["last"]).dt.tz_localize("UTC") + pd.Timedelta(hours=23)
    return e


if __name__ == "__main__":
    m = pd.read_csv(OUT / "m_trades.csv.gz", parse_dates=["entry", "exit"])
    p = pd.read_csv(OUT / "p_trades.csv.gz", parse_dates=["entry", "exit"])
    feats = pd.read_csv(OUT / "features_m.csv", parse_dates=["t"])
    all_days = pd.date_range(run.M_START, run.LAST, freq="D")
    fridays = all_days[all_days.day_of_week == 4]
    ep = episodes()
    vals = pd.read_csv(OUT / "versions_all.csv")
    ctl = pd.read_csv(OUT / "controls_all.csv")
    pv = pd.read_csv(OUT / "q_versions_all.csv")
    lines, eprows, mp, worst = [], [], [], []
    for v in FIN:
        st, ds, dw, ten, flt, mg = run.V[v]
        sel = run.select(m, feats, v, fridays)
        sel = sel[sel.exit <= run.LAST]
        b = sel[sel.variant == "base"].copy()
        b["period"] = np.where(b.entry < run.SPLIT, "design", "validation")
        b.to_csv(OUT / f"fin_trades_{v}.csv", index=False)
        for _, e in ep.iterrows():
            q = b[(b.entry >= e["first"]) & (b.entry <= e["last"])]
            if len(q):
                eprows.append({"version": v, "regime": e.regime, "first": e["first"].date(), "last": e["last"].date(),
                               "period": "design" if e["first"] < run.SPLIT else "validation", "n": len(q),
                               "meanR": round(q.R.mean(), 4), "sumR": round(q.R.sum(), 2), "win": round(100 * (q.R > 0).mean(), 1)})
        ev = pd.DataFrame([r for r in eprows if r["version"] == v and r["period"] == "validation"])
        pos_share = float((ev.meanR > 0).mean()) if len(ev) else np.nan
        # engine M vs engine P on the same coin-Fridays (P exists 2024-11-22 on)
        ps = run.select(p, feats, v, fridays)
        ps = ps[(ps.variant == "base") & (ps.exit <= run.LAST)]
        j = b.merge(ps[["entry", "coin", "credit", "maxloss", "R", "strikes"]], on=["entry", "coin"], suffixes=("_m", "_p"))
        mp.append({"version": v, "matched": len(j), "credit_ratio_med": round(float((j.credit_m / j.credit_p).median()), 3),
                   "creditshare_m": round(float((j.credit_m / (j.maxloss_m + j.credit_m)).mean()), 4),
                   "creditshare_p": round(float((j.credit_p / (j.maxloss_p + j.credit_p)).mean()), 4),
                   "meanR_m": round(j.R_m.mean(), 4), "meanR_p": round(j.R_p.mean(), 4),
                   "same_sign_share": round(float((np.sign(j.R_m) == np.sign(j.R_p)).mean()), 3)})
        worst.append(b.nsmallest(8, "R")[["entry", "coin", "regime", "dvol_f", "spot", "strikes", "R"]].assign(version=v))
        # pass rule
        d = vals[(vals.version == v) & (vals.period == "design")].iloc[0]
        va = vals[(vals.version == v) & (vals.period == "validation")].iloc[0]
        cd = ctl[(ctl.version == v) & (ctl.period == "design")].iloc[0]
        cv = ctl[(ctl.version == v) & (ctl.period == "validation")].iloc[0]
        par = run.parent(v)
        pd_ = vals[(vals.version == par) & (vals.period == "design")].iloc[0] if par else None
        pp = pv[(pv.version == v) & (pv.period == "validation")]
        bv = b[b.period == "validation"]
        wk = (bv.entry - pd.Timestamp("2021-01-01", tz="UTC")).dt.days // 7
        rank = wk.map(bv.groupby(wk).R.sum()).rank(method="dense", ascending=False)
        nb10 = float(bv.R[rank > 10].mean())
        checks = {
            "D trades>=30 & days>=20": d.n >= 30 and d.days >= 20, "D meanR>0 & p5>0": d.meanR > 0 and d.p5 > 0,
            "D PF>=1.2": d.PF >= 1.2, "D 2x costs>0": d.meanR_x2 > 0,
            "D beats random": cd.pctile > 50, "D beats always-sell": (pd_ is None) or d.meanR > pd_.meanR,
            "V trades>=30 & days>=20": va.n >= 30 and va.days >= 20, "V meanR>0": va.meanR > 0,
            "V 2x costs>0": va.meanR_x2 > 0, "V PF>=1.1": va.PF >= 1.1, "V no best 10 weeks>0": nb10 > 0,
            "V each coin>0": va.mean_BTC > 0 and va.mean_ETH > 0, "V beats random": cv.pctile > 50,
            "V >= half episodes positive": pos_share >= 0.5,
            "V engine P meanR>0": bool(len(pp)) and float(pp.meanR.iloc[0]) > 0,
        }
        lines.append(f"{v} {run.V[v]} -> {'PASS' if all(checks.values()) else 'FAIL'}; "
                     f"no_best10wk={nb10:.4f}; episodes positive {pos_share:.2f}; failed: "
                     + ", ".join(k for k, ok in checks.items() if not ok))
    pd.DataFrame(eprows).to_csv(OUT / "fin_episodes.csv", index=False)
    pd.DataFrame(mp).to_csv(OUT / "fin_m_vs_p.csv", index=False)
    pd.concat(worst).to_csv(OUT / "fin_worst.csv", index=False)
    (OUT / "fin_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(pd.DataFrame(mp).to_string(index=False))
