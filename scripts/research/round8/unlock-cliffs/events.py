"""Step 3: design event table, perp panel and data checks. Nothing dated 2024-07-01 or later is read (lib guard), and
an event is kept only when its exit day is before 2024-07-01.

Event (fixed grid, H-U): a cliff coin-day of at least X% (X in 2, 5) of the supply already unlocked at the start of
the day, isolated = no other >= X% cliff of the same coin in the previous 30 days. Entry: short at the daily open
(00:00 UTC) of T-14 or T-7; exit at the daily open of T+1 or T+14. Needs a traded perp day at entry.
Insider event = insiders + privateSale hold at least half of that day's cliff tokens (category remapped from the
protocol's own label->category table when the allocation says 'Uncategorized').

Writes: panel_open.parquet, panel_fund.parquet (cumulative funding before each day 00:00), events_design.parquet,
coin_days_design.parquet, data_check.txt.

  .venv/bin/python -I scripts/research/round8/unlock-cliffs/events.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

ENTRY = (14, 7)
EXIT = (1, 14)
XS = (2.0, 5.0)


def build_panel() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    fo, ff, fh = lib.OUT / "panel_open.parquet", lib.OUT / "panel_fund.parquet", lib.OUT / "panel_close.parquet"
    if fo.exists() and ff.exists() and fh.exists():
        return pd.read_parquet(fo), pd.read_parquet(ff), pd.read_parquet(fh)
    syms = sorted(json.loads((lib.BV / "perp_coin_symbols.json").read_text()))
    op, cl, fu = {}, {}, {}
    for s in syms:
        d = lib.perp_daily(s)
        if d is None:
            continue
        op[s], cl[s] = d["open"], d["close"]
        fc = lib.funding_cum(s)
        if fc is not None:
            days = d.index
            pos = fc.index.searchsorted(days, side="left") - 1          # settlements strictly before 00:00
            v = np.where(pos >= 0, fc.to_numpy()[np.clip(pos, 0, None)], 0.0)
            v[days < fc.index[0] - pd.Timedelta("8h")] = np.nan       # before the funding history starts
            fu[s] = pd.Series(v, index=days)
    O, C, F = pd.DataFrame(op).sort_index(), pd.DataFrame(cl).sort_index(), pd.DataFrame(fu).sort_index()
    assert O.index.max() < lib.CUT and F.index.max() < lib.CUT
    O.to_parquet(fo), F.to_parquet(ff), C.to_parquet(fh)
    return O, F, C


def main() -> None:
    O, F, C = build_panel()
    mp = lib.mapping()
    protos = {p["slug"]: p for p in lib.protocols()}
    cd_rows, ev = [], []
    for slug, (gecko, perp) in mp.items():
        p = protos.get(slug)
        if p is None or perp not in O.columns:
            continue
        rows = lib.coin_days(p)
        live = O[perp].dropna().index
        first = live[0]
        for r in rows:
            cd_rows.append({"slug": slug, "perp": perp, "T": pd.Timestamp(r["day"] * 86400, unit="s", tz="UTC"),
                            "pct": r["pct"], "ins_share": r["ins_share"], "top_cat": r["top_cat"], "amt": r["amt"],
                            "prev": r["prev"], "total": p["total"]})
        for x in XS:
            for r in lib.isolated(rows, x):
                T = pd.Timestamp(r["day"] * 86400, unit="s", tz="UTC")
                for eo in ENTRY:
                    e = T - pd.Timedelta(days=eo)
                    if e not in live:
                        continue                                   # no traded perp day at entry
                    for xo in EXIT:
                        x_day = T + pd.Timedelta(days=xo)
                        if x_day >= lib.CUT:
                            continue                               # exit in the holdout: not a design event
                        ev.append({"slug": slug, "perp": perp, "X": x, "entry_off": eo, "exit_off": xo, "T": T,
                                   "entry": e, "exit": x_day, "pct": r["pct"], "ins": r["ins_share"] >= 0.5,
                                   "ins_share": r["ins_share"], "top_cat": r["top_cat"],
                                   "pct_max": (100 * r["amt"] / p["total"]) if p["total"] else np.nan,
                                   "perp_first": first})
    E = pd.DataFrame(ev)
    CD = pd.DataFrame(cd_rows)
    assert E["exit"].max() < lib.CUT and E["T"].max() < lib.CUT
    # prices and funding
    eo, xo, xc, fe, fx, fallback = [], [], [], [], [], []
    for r in E.itertuples():
        o = O[r.perp]
        eo.append(o.loc[r.entry])
        if r.exit in o.index and np.isfinite(o.loc[r.exit]):
            xo.append(o.loc[r.exit]); fallback.append(False)
        else:                                                      # perp stopped trading inside the window
            c = C[r.perp].loc[:r.exit - pd.Timedelta("1D")].dropna()
            xo.append(c.iloc[-1]); fallback.append(True)
        f = F[r.perp].dropna() if r.perp in F.columns else pd.Series(dtype=float)
        fe.append(f.get(r.entry, np.nan))
        fl = f.loc[:r.exit]                                        # cum funding before the exit day (or last known)
        fx.append(fl.iloc[-1] if len(fl) else np.nan)
    E["px_in"], E["px_out"], E["exit_fallback"] = eo, xo, fallback
    E["fund"] = np.array(fx) - np.array(fe)                        # short receives positive funding
    E["gross"] = -(E["px_out"] / E["px_in"] - 1)
    E["net"] = E["gross"] - 0.004 + E["fund"].fillna(0.0)
    E["fund_missing"] = E["fund"].isna()
    E["age_days"] = (E["T"] - E["perp_first"]).dt.days
    E["week"] = E["entry"].dt.to_period("W-SUN").dt.start_time
    E["year"] = E["T"].dt.year
    E.to_parquet(lib.OUT / "events_design.parquet")
    CD.to_parquet(lib.OUT / "coin_days_design.parquet")

    # ---- data check -----------------------------------------------------------------------------------------
    L = []
    L.append(f"max bar date loaded in panel: {O.index.max():%Y-%m-%d} (assert < {lib.CUT:%Y-%m-%d}); "
             f"max funding day {F.index.max():%Y-%m-%d}; max event T {E['T'].max():%Y-%m-%d}; max exit {E['exit'].max():%Y-%m-%d}")
    L.append(f"mapped protocols {len(mp)}; with perp bars before cut {sum(1 for s, (g, p) in mp.items() if p in O.columns)}")
    for x in XS:
        for eo_ in ENTRY:
            for xo_ in EXIT:
                c = E[(E.X == x) & (E.entry_off == eo_) & (E.exit_off == xo_)]
                L.append(f"cell X>={x:g}% T-{eo_}->T+{xo_}: events {len(c)} coins {c.perp.nunique()} weeks {c.week.nunique()} "
                         f"by year {dict(c.year.value_counts().sort_index())} exit_fallback {int(c.exit_fallback.sum())} "
                         f"fund_missing {int(c.fund_missing.sum())} insider {int(c.ins.sum())}")
    # isolated cliffs before the perp existed (lost for lack of a bar at entry), all >= 2%
    allx = []
    for slug, (g, p) in mp.items():
        if slug in protos and p in O.columns:
            allx += [(p, r["day"]) for r in lib.isolated(lib.coin_days(protos[slug]), 2.0)]
    L.append(f"isolated >=2% cliffs on mapped coins before cut (any date): {len(allx)}; "
             f"by year {dict(pd.Series([pd.Timestamp(d * 86400, unit='s').year for _, d in allx]).value_counts().sort_index())}")
    # bar sanity (memory bar-sanity-before-backtest) on the coins used, hourly candles, by year
    used = sorted(E.perp.unique())
    parts = []
    for s in used:
        h = lib._read(lib.BV / "perp_1h" / f"{s}.parquet", "time")
        parts.append(pd.DataFrame({"y": h.index.year, "flat": (h.high == h.low).to_numpy(), "oc": (h.open == h.close).to_numpy(),
                                   "z": ((h[["open", "high", "low", "close"]].fillna(0) <= 0).any(axis=1)).to_numpy(),
                                   "qv0": (~(h.quote_volume > 0)).to_numpy()}))
    a = pd.concat(parts).groupby("y")
    L.append("hourly bar sanity on the coins used (share of bars, %): " + "; ".join(
        f"{y}: n={len(g)} flat={100 * g.flat.mean():.2f} o=c={100 * g.oc.mean():.2f} zero_px={100 * g.z.mean():.3f} qv0={100 * g.qv0.mean():.2f}"
        for y, g in a))
    dd = []
    for s in used:
        d = lib.perp_daily(s)
        dd.append(pd.DataFrame({"y": d.index.year, "flat": (d.high == d.low).to_numpy(), "short": (d.hours < 24).to_numpy()}))
    b = pd.concat(dd).groupby("y")
    L.append("daily bars on the coins used: " + "; ".join(f"{y}: n={len(g)} flat={100 * g.flat.mean():.2f}% <24h={100 * g.short.mean():.2f}%" for y, g in b))
    (lib.OUT / "data_check.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
