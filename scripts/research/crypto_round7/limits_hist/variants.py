"""Round 7 follow-up (2026-12-05): the bot's level-limit plans with a smaller stop or a farther target, on history.

Rassam: winners could have earned more with a smaller stop or a higher take-profit. The 228 paper trades say a 3x
target and a half stop look better, but that is one week. This reruns every stored plan of the 2020-2026 study
(work1_<kind>_k<k>/<coin>.parquet, made by gen.py with the live plan code) with one thing changed, exit style "hold":
  S0.5 S0.75   stop distance x 0.5 / 0.75 from the limit, same target price (R is the new, smaller risk)
  T1.5 T2 T3   target distance x 1.5 / 2 / 3 from the limit, same stop
  P            the plan unchanged: must reproduce the stored L_hold result (printed as a check)
One position a coin and side: a plan made while that variant's earlier plan on the coin is still pending or open is
dropped (a farther target holds longer). Plans the plain run never made cannot be added, so a shorter-holding variant
is slightly under-counted. Unfilled = 0R. Protocol and pass rule: vault/30-Research/2026-12-05 IDX strategies round 7,
trade anatomy.md, section Crypto. DESIGN = plans decided before 2024-07-01; the rest is printed only for the one variant named in --holdout=TAG.

  .venv/bin/python -I scripts/research/crypto_round7/limits_hist/variants.py intraday 24 [--holdout=S0.5]
"""
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
from common import OUT, TF_S
from engine import run_limit
from gen import bars_of, costs_of, segments

from edgewise.screener import limits

CUT = pd.Timestamp("2024-07-01", tz="UTC").timestamp()
VARIANTS = {"P": (1.0, 1.0), "S0.5": (0.5, 1.0), "S0.75": (0.75, 1.0), "T1.5": (1.0, 1.5), "T2": (1.0, 2.0), "T3": (1.0, 3.0)}


def work(args: tuple[str, str, int]) -> pd.DataFrame | None:
    spot, kind, k = args
    src = OUT / f"work1_{kind}_k{k}" / f"{spot}.parquet"
    plans = pd.read_parquet(src) if src.exists() else pd.DataFrame()
    if plans.empty:
        return None
    step = TF_S[limits.PLAN_TF[kind]]
    perp_c, spot_c, _ = costs_of(spot)
    walks = [bars_of(dh, 3600) for _, dh in segments(spot, limits.PLAN_TF[kind])]
    out = []
    for (seg, side), g in plans.sort_values("t_dec").groupby(["seg", "side"]):
        B, sgn = walks[int(seg)], (1 if side == "long" else -1)
        busy = dict.fromkeys(VARIANTS, -1.0)
        for p in g.itertuples():
            cost = perp_c if p.perp else spot_c
            expires = p.t_open + (1 + limits.VALID_BARS) * step
            row = {"t_dec": p.t_dec, "side": side, "stored": p.L_hold_r if p.L_hold_filled else 0.0}
            for tag, (ks, kt) in VARIANTS.items():
                if p.t_dec < busy[tag]:
                    continue  # that variant still has this coin's earlier plan pending or open
                r = run_limit(sgn, p.L, p.L - sgn * ks * p.dist0, p.L + sgn * kt * p.rt, int(p.j0), expires, B, cost, None)
                row[tag] = r["r"] if r["filled"] else 0.0
                row[f"{tag}_f"] = int(r["filled"])
                busy[tag] = (r["exit_ts"] + B.step) if r["filled"] else r["end_ts"]
            out.append(row)
    return pd.DataFrame(out)


def table(d: pd.DataFrame, label: str, tags: tuple[str, ...] = tuple(VARIANTS)) -> None:
    print(f"\n{label}: {len(d):,} plans")
    for side in ("long", "short"):
        s = d[d["side"] == side]
        for tag in tags:
            v = s[tag].dropna().to_numpy(float)
            f = s[f"{tag}_f"].dropna().to_numpy(float)
            if not len(v):
                continue
            t = v.mean() / (v.std(ddof=1) / len(v) ** 0.5)
            fills = v[f > 0]
            print(f"  {side:5} {tag:5} plans {len(v):>7,} filled {100 * f.mean():4.1f}%  R a plan {v.mean():+.4f} (t {t:+.1f})  "
                  f"R a fill {fills.mean():+.3f}  win {100 * (fills > 0).mean():4.1f}%")


if __name__ == "__main__":
    kind, k = sys.argv[1], int(sys.argv[2])
    coins = sorted(p.stem for p in (OUT / f"work1_{kind}_k{k}").glob("*.parquet"))
    with Pool(6) as pool:
        d = pd.concat([x for x in pool.imap_unordered(work, [(c, kind, k) for c in coins]) if x is not None], ignore_index=True)
    print(f"check: plain rerun against the stored result, largest difference {np.abs(d['P'] - d['stored']).max():.6f}R over {len(d):,} plans")
    table(d[d["t_dec"] < CUT], f"{kind} DESIGN (before 2024-07-01)")
    look = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--holdout=")), None)
    if look:  # one look: the plain plan (already known, D-157) and the one variant that passed the design rule
        table(d[d["t_dec"] >= CUT], f"{kind} HOLDOUT (2024-07-01 on)", ("P", look))
