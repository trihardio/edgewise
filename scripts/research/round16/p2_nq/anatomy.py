"""Choose-slice anatomy of a version's trades (PHASE2.md step 1). Reads ONLY rows whose slice is 'choose'.

    .venv/bin/python anatomy.py <trades.parquet> <out.md>
Breakdowns: instrument, side, regime, weekday, entry minute, trade number in the day, exit reason, holding time,
gap / sigma, band width (sigma) vs its own 250-session median, cost share of 1R, entry overshoot beyond the band,
prior-day range vs ADR, the daily vol-target weight, R tails, the best-day concentration, MFE and hold-to-close.
Post-entry facts (MFE, hold-to-close) are for reading where it loses only; filters may use only pre-entry columns.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import base as B  # noqa: E402

C = B.C


def day_feats(inst: str) -> pd.DataFrame:
    g = C.grid(inst)
    c = pd.Series(g["C"])
    ret = c.pct_change()
    sd14 = ret.rolling(14, min_periods=10).std().shift(1)  # known before the open
    rng = pd.Series(g["H"] - g["L"])
    return pd.DataFrame({"date": list(g["days"]), "O": g["O"], "Cp": g["Cp"], "ADR": g["ADR"],
                         "regime": g["regime"], "sd14": sd14.to_numpy(),
                         "prev_rng_adr": (rng.shift(1) / pd.Series(g["ADR"])).to_numpy(),
                         "wd": pd.DatetimeIndex(pd.to_datetime(list(g["days"]))).weekday}).set_index("date")


def add_feats(tr: pd.DataFrame) -> pd.DataFrame:
    parts = []
    for inst, t in tr.groupby("inst"):
        f = day_feats(inst)
        t = t.join(f, on="date")
        b = B.bars(inst)
        hi, lo, cl = b.high.to_numpy(float), b.low.to_numpy(float), b.close.to_numpy(float)
        ix = b.index.asi8
        mfe, mae, hold_close = [], [], []
        for x in t.itertuples():
            i0 = int(np.searchsorted(ix, pd.Timestamp(x.entry_t).value))
            i1 = int(np.searchsorted(ix, pd.Timestamp(x.exit_t).value))
            sess_end = pd.Timestamp(x.date).tz_localize(C.NY) + pd.Timedelta(hours=16)
            i2 = int(np.searchsorted(ix, sess_end.tz_convert("UTC").value))
            seg_h, seg_l = hi[i0:max(i1, i0 + 1)], lo[i0:max(i1, i0 + 1)]
            if x.side > 0:
                mfe.append((seg_h.max() - x.entry) / x.risk)
                mae.append((x.entry - seg_l.min()) / x.risk)
            else:
                mfe.append((x.entry - seg_l.min()) / x.risk)
                mae.append((seg_h.max() - x.entry) / x.risk)
            px = cl[max(i2 - 1, i0)]
            hold_close.append(((px - x.entry) * x.side - (x.entry - x.exit) * 0) / x.risk)
        t["mfe"], t["mae"], t["r_hold16"] = mfe, mae, hold_close
        parts.append(t)
    tr = pd.concat(parts).sort_values("entry_t")
    ny = pd.DatetimeIndex(tr.entry_t).tz_convert(C.NY)
    tr["entry_min"] = (ny.hour * 60 + ny.minute - 570).to_numpy()
    tr["hold_min"] = ((pd.to_datetime(tr.exit_t, utc=True) - pd.to_datetime(tr.entry_t, utc=True))
                      .dt.total_seconds() / 60).to_numpy()
    tr["sig"] = tr.risk / tr.O
    tr["gap_sig"] = (tr.O / tr.Cp - 1).abs() / tr.sig
    tr["cost_share"] = 2 * tr.inst.map(B.COST) / tr.risk
    tr["over"] = np.where(tr.side > 0, tr.entry - tr.ub, tr.lb - tr.entry) / tr.risk
    tr["nth"] = tr.groupby(["inst", "date"]).cumcount() + 1
    tr["vt_w"] = (0.01 / tr.sd14).clip(upper=4)  # the paper's leverage form, min(4, 2% / sigma_daily), at 1%
    return tr


def table(t: pd.DataFrame, col: str, bins=None, q=None) -> str:
    x = t[col]
    if q:
        x = pd.qcut(x, q, duplicates="drop")
    elif bins is not None:
        x = pd.cut(x, bins)
    g = t.groupby(x, observed=True).r
    rows = [f"| {k} | {len(v)} | {v.mean():+.3f} | {(v > 0).mean():.2f} | {v.sum():+.1f} |" for k, v in g]
    return f"\n**{col}**\n\n| bucket | n | mean R | win | total R |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n"


def main(src: str, dst: str):
    tr = pd.read_parquet(src)
    tr = tr[tr.slice == "choose"].drop(columns=["regime", "gap_sig"], errors="ignore").copy()  # choose only
    tr = add_feats(tr)
    r = tr.r
    day = tr.groupby("date").r.sum().sort_values(ascending=False)
    md = [f"# Anatomy (choose slice only): {src}\n",
          f"n {len(tr)}, mean {r.mean():+.4f}R, total {r.sum():+.1f}R, win {(r > 0).mean():.3f}, days {len(day)}",
          f"best 10 days {day.head(10).sum():+.1f}R, worst 10 days {day.tail(10).sum():+.1f}R, "
          f"without best 10 days mean {tr[~tr.date.isin(day.index[:10])].r.mean():+.4f}R",
          f"R quantiles 1/5/25/50/75/95/99%: {np.round(np.percentile(r, [1, 5, 25, 50, 75, 95, 99]), 2).tolist()}",
          f"MFE median {tr.mfe.median():.2f}R; trades with MFE >= 1R that closed < 0: {((tr.mfe >= 1) & (r < 0)).sum()}"
          f" ({tr[(tr.mfe >= 1) & (r < 0)].r.sum():+.1f}R); hold-to-16:00 instead of the exit: mean "
          f"{(tr.r_hold16 - tr.cost_share).mean():+.4f}R (net, approx)"]
    for col, kw in [("inst", {}), ("side", {}), ("regime", {}), ("wd", {}), ("entry_min", {}), ("nth", {}),
                    ("why", {}), ("hold_min", dict(bins=[0, 30, 60, 120, 240, 400])), ("gap_sig", dict(q=5)),
                    ("sig", dict(q=5)), ("cost_share", dict(q=5)), ("over", dict(q=5)),
                    ("prev_rng_adr", dict(q=5)), ("vt_w", dict(q=5)), ("mfe", dict(bins=[0, .5, 1, 2, 3, 99]))]:
        md.append(table(tr, col, **kw))
    sig_med = tr.groupby("inst").sig.transform("median")
    tr["sig_rel"] = tr.sig / sig_med
    md.append(table(tr, "sig_rel", q=5))
    md.append("\n**by side x regime**\n\n" + tr.groupby(["regime", "side"]).r.agg(["size", "mean", "sum"])
              .round(3).to_string())
    md.append("\n**by year (choose months only)**\n\n" + tr.groupby(pd.DatetimeIndex(pd.to_datetime(tr.date)).year)
              .r.agg(["size", "mean", "sum"]).round(3).to_string())
    open(dst, "w").write("\n".join(md) + "\n")
    tr.to_parquet(dst.replace(".md", "_feats.parquet"))
    print(md[1], "|", md[2])


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2])
