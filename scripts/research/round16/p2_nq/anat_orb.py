"""Choose-slice anatomy for S2 (O1g4 family). Reads ONLY rows whose slice is 'choose'.

    .venv/bin/python anat_orb.py <trades.parquet> <out.md>
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import anatomy as A  # noqa: E402
import base as B  # noqa: E402

C = B.C


def add_feats(tr: pd.DataFrame) -> pd.DataFrame:
    parts = []
    for inst, t in tr.groupby("inst"):
        g = C.grid(inst)
        f = A.day_feats(inst)
        f["ONR_adr"] = g["ONR"] / g["ADR"]
        f["body5"] = np.abs(g["close"][:, 4] - g["open"][:, 0]) / (np.nanmax(g["high"][:, :5], 1)
                                                                    - np.nanmin(g["low"][:, :5], 1))
        f["first5_adr"] = (np.nanmax(g["high"][:, :5], 1) - np.nanmin(g["low"][:, :5], 1)) / g["ADR"]
        t = t.join(f, on="date")
        b = B.bars(inst)
        hi, lo, ix = b.high.to_numpy(float), b.low.to_numpy(float), b.index.asi8
        mfe = []
        for x in t.itertuples():
            i0 = int(np.searchsorted(ix, pd.Timestamp(x.entry_t).value))
            i1 = max(int(np.searchsorted(ix, pd.Timestamp(x.exit_t).value)), i0 + 1)
            ref = x.stop + x.side * x.risk
            mfe.append(((hi[i0:i1].max() - ref) if x.side > 0 else (ref - lo[i0:i1].min())) / x.risk)
        t["mfe"] = mfe
        parts.append(t)
    tr = pd.concat(parts)
    tr["risk_adr"] = tr.risk / tr.ADR
    tr["gap_adr"] = (tr.O - tr.Cp) * tr.side / tr.ADR  # gap in the trade's direction
    tr["hold_min"] = ((pd.to_datetime(tr.exit_t, utc=True) - pd.to_datetime(tr.entry_t, utc=True))
                      .dt.total_seconds() / 60).to_numpy()
    return tr


def main(src: str, dst: str):
    tr = pd.read_parquet(src)
    tr = tr[tr.slice == "choose"].drop(columns=["regime"], errors="ignore").copy()
    tr = add_feats(tr)
    r = tr.r
    day = tr.groupby("date").r.sum().sort_values(ascending=False)
    md = [f"# S2 anatomy (choose slice only): {src}\n",
          f"n {len(tr)}, mean {r.mean():+.4f}R, total {r.sum():+.1f}R, win {(r > 0).mean():.3f}",
          f"best 10 days {day.head(10).sum():+.1f}R; without them mean {tr[~tr.date.isin(day.index[:10])].r.mean():+.4f}R",
          f"R quantiles 1/5/25/50/75/95/99%: {np.round(np.percentile(r, [1, 5, 25, 50, 75, 95, 99]), 2).tolist()}",
          f"stops that first reached >= 1R MFE: {((tr.why == 'stop') & (tr.mfe >= 1)).sum()}; >= 2R: "
          f"{((tr.why == 'stop') & (tr.mfe >= 2)).sum()}; targets hit {(tr.why == 'target').sum()}"]
    for col, kw in [("inst", {}), ("side", {}), ("regime", {}), ("wd", {}), ("why", {}),
                    ("hold_min", dict(bins=[-1, 5, 30, 120, 240, 400])), ("risk_adr", dict(q=5)),
                    ("cost_r", dict(q=5)), ("gap_adr", dict(q=5)), ("body5", dict(q=5)), ("first5_adr", dict(q=5)),
                    ("prev_rng_adr", dict(q=5)), ("ONR_adr", dict(q=5)), ("vt_w", dict(q=5)),
                    ("mfe", dict(bins=[-99, 0.5, 1, 2, 3, 5, 99]))]:
        if col == "vt_w":
            tr["vt_w"] = (0.01 / tr.sd14).clip(upper=4)
        md.append(A.table(tr, col, **kw))
    md.append("\n**by side x regime**\n\n" + tr.groupby(["regime", "side"]).r.agg(["size", "mean", "sum"])
              .round(3).to_string())
    md.append("\n**by inst x side**\n\n" + tr.groupby(["inst", "side"]).r.agg(["size", "mean", "sum"])
              .round(3).to_string())
    md.append("\n**by year (choose months only)**\n\n" + tr.groupby(pd.DatetimeIndex(pd.to_datetime(tr.date)).year)
              .r.agg(["size", "mean", "sum"]).round(3).to_string())
    open(dst, "w").write("\n".join(md) + "\n")
    print(md[1], "|", md[2], "|", md[4])


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2])
