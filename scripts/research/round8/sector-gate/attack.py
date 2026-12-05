"""Round 8, sector gate (H-S), steps 4-5: where the gated trades come from, and attacks on the result. DESIGN ONLY.

Reads the runs saved by run_gate.py and keeps design trades (entries from 2018-01-01) before anything else; holdout rows
are dropped unread. The signal session of a trade is the stock's session before the entry fill (as round 6).
  concentration   per S version: share of design trades by sector and by entry year, and the largest sector-year cell
  coverage        stocks without a sector in today's map, and the parent trades they hold (never gated in)
  young members   the S3 gate rebuilt from stocks with bars before 2017-07-01 only (no later listing moves a sector's
                  mean): agreement with the plain S3 gate on each parent's design signal days
  survivorship    the exchange's own daily summaries (2021-11-23 on) list every stock that traded that day: liquid
                  stock-days of stocks missing from today's Yahoo universe (delisted or silent), by year
  small sectors   S3 and S5 trades by the liquid member count of the stock's sector at the signal
  own momentum    2x2 on each parent's design trades: sector top 3 at the signal x own 126-session return in the top
                  third; and the root test double-sorted: sector top minus bottom tercile within own-return terciles
  halves          expectancy of P, S3, S5 on 2018-2020 (before IDX-IC existed, 25 January 2021) and 2021-2026

  .venv/bin/python "scripts/research/round8/sector-gate/attack.py"     (writes attack.txt, prints a short summary)
"""
from __future__ import annotations

import json
import pickle
import statistics as st
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
from idx_round7_variants import PARENTS
from sector_table import D0, D1, LIQ, OUT, build, per_stock, sectors

ALL = OUT / "all"
TZ = "Asia/Jakarta"
lines: list[str] = []


def say(s: str = "") -> None:
    lines.append(s)


def design(stem: str, tag: str) -> list[dict]:
    f = ALL / f"{stem}--{tag}.json"
    return [t for t in json.loads(f.read_text()) if not t["h"]] if f.exists() else []


def signal_days(ts: list[dict], px: pd.DataFrame) -> list[pd.Timestamp | None]:
    out = []
    for t in ts:
        days = px[t["symbol"]].dropna().index
        e = pd.Timestamp(t["entry_time"], unit="s", tz="UTC").tz_convert(TZ).normalize().tz_localize(None)
        pos = days.searchsorted(e) - 1
        out.append(days[pos] if pos >= 0 else None)
    return out


def at(frame: pd.DataFrame, ts: list[dict], days: list) -> np.ndarray:
    return np.array([frame.at[d, t["symbol"]] if d is not None else np.nan for t, d in zip(ts, days, strict=True)], dtype=float)


def exp(rs: list[float] | np.ndarray) -> str:
    rs = list(rs)
    return f"n {len(rs):4} exp {st.fmean(rs):+.3f}R win {100 * np.mean(np.array(rs) > 0):.0f}%" if rs else "n    0"


def year(t: dict) -> int:
    return datetime.fromtimestamp(t["entry_time"], UTC).year


def main() -> None:
    px, val = pickle.loads((OUT / "panel.pkl").read_bytes())
    tab = pickle.loads((OUT / "table.pkl").read_bytes())
    gates = pickle.loads((OUT / "gates.pkl").read_bytes())
    sec = sectors(px.columns)
    member_cnt = tab["cnt"].reindex(columns=[k if isinstance(k, str) else "__none__" for k in sec.to_numpy()])
    member_cnt.columns = sec.index

    say("== concentration (design trades of each gated version)")
    for stem in PARENTS:
        for tag in ("S3", "S5"):
            ts = design(stem, tag)
            if not ts:
                continue
            by_sec = Counter(sec[t["symbol"]] for t in ts)
            by_year = Counter(year(t) for t in ts)
            cell = Counter((sec[t["symbol"]], year(t)) for t in ts)
            (cs, cy), cn = cell.most_common(1)[0]
            r_sec = {k: sum(t["r"] for t in ts if sec[t["symbol"]] == k) for k in by_sec}
            top_r = max(r_sec, key=r_sec.get)
            say(f"{stem} {tag}: {len(ts)} trades; sectors " + ", ".join(f"{k[:12]} {100 * v / len(ts):.0f}%" for k, v in by_sec.most_common(4))
                + "; years " + " ".join(f"{y}:{100 * by_year[y] / len(ts):.0f}%" for y in sorted(by_year))
                + f"; largest cell {cs[:12]} {cy} {100 * cn / len(ts):.0f}%; sector with most R {top_r[:12]} "
                  f"{100 * r_sec[top_r] / sum(t['r'] for t in ts):.0f}% of total R")

    say("\n== coverage of today's sector map")
    none = [s for s in sec.index if not isinstance(sec[s], str)]
    say(f"stocks without a sector: {none}; parent design trades in them: "
        + ", ".join(f"{s[4:12]} {sum(t['symbol'] in none for t in design(s, 'P'))}" for s in PARENTS))

    say("\n== young members: S3 from stocks with bars before 2017-07-01 only, agreement with S3 on parent signal days")
    old = [c for c in px.columns if px[c].first_valid_index() is not None and px[c].first_valid_index() < pd.Timestamp("2017-07-01")]
    s3_old = (per_stock(build(px[old], val[old])["rank"], sec) <= 3).astype(float)  # every stock, ranks from old members
    say(f"stocks with bars before 2017-07-01: {len(old)} of {px.shape[1]} (the plain gate uses all; later listings join a "
        f"sector's mean once they have 126 sessions and Rp 1 bn traded)")
    for stem in PARENTS:
        ts = design(stem, "P")
        d = signal_days(ts, px)
        a, b = at(gates["S3"], ts, d), at(s3_old, ts, d)
        m = ~np.isnan(a) & ~np.isnan(b)
        both = [t["r"] for t, x, y in zip(ts, a, b, strict=True) if x == 1 and y == 1]
        only_new = [t["r"] for t, x, y in zip(ts, a, b, strict=True) if x == 1 and y == 0]
        say(f"{stem}: agree on {100 * np.mean(a[m] == b[m]):.1f}% of {int(m.sum())} signals; S3 in both {exp(both)}; "
            f"S3 only with young members {exp(only_new)}")

    say("\n== survivorship: the exchange's daily summaries (2021-11-23 on), liquid stock-days of stocks not in today's universe")
    try:
        from edgewise.brief import data as bdata

        p = bdata.official_panel()
        v = p["value"].sort_index()
        liq = v.rolling(20, min_periods=20).mean() >= LIQ
        uni = {c.split(":")[1] for c in px.columns}
        v = v[[c for c in v.columns if len(str(c)) == 4 and str(c).isalpha()]]  # shares only (no warrants or rights)
        out = [c for c in v.columns if c not in uni]
        smap_codes = {c for c in sec.index if isinstance(sec[c], str)}
        for y, g in liq.groupby(liq.index.year):
            tot = int(g.to_numpy().sum())
            miss = int(g[out].to_numpy().sum())
            say(f"{y}: liquid stock-days {tot}, of stocks missing from the universe {miss} ({100 * miss / max(tot, 1):.1f}%)")
        say(f"codes in the summaries {v.shape[1]}, missing from the universe {len(out)}; universe stocks with a sector {len(smap_codes)}")
    except Exception as e:  # noqa: BLE001 - the summaries are optional on disk
        say(f"official summaries not available: {str(e)[:80]}")

    say("\n== small sectors: gated trades by liquid members of the stock's sector at the signal")
    for stem in PARENTS:
        for tag in ("S3", "S5"):
            ts = design(stem, tag)
            if not ts:
                continue
            c = at(member_cnt, ts, signal_days(ts, px))
            parts = [f"{lab} {exp([t['r'] for t, k in zip(ts, c, strict=True) if lo <= k < hi])}"
                     for lab, lo, hi in (("3-9", 3, 10), ("10-19", 10, 20), ("20+", 20, 1e9))]
            say(f"{stem} {tag}: " + " | ".join(parts))

    say("\n== own momentum: parent design trades, sector top 3 (S3) x own 126-session return top third (OWN), at the signal")
    for stem in PARENTS:
        ts = design(stem, "P")
        d = signal_days(ts, px)
        a, b = at(gates["S3"], ts, d), at(gates["OWN"], ts, d)
        cells = {(i, j): [t["r"] for t, x, y in zip(ts, a, b, strict=True) if x == i and y == j] for i in (1, 0) for j in (1, 0)}
        say(f"{stem}: S3&OWN {exp(cells[1, 1])} | S3 only {exp(cells[1, 0])} | OWN only {exp(cells[0, 1])} | neither {exp(cells[0, 0])}")

    say("\n== root test double-sorted: sector top minus bottom tercile (forward 20 and 60 sessions) within own-return terciles")
    liquid = val.apply(lambda c: c.dropna().rolling(20).mean()).reindex(px.index) >= LIQ
    ret = px.apply(lambda c: c.dropna() / c.dropna().shift(126) - 1).reindex(px.index)
    terc = np.ceil(3 * tab["r"].div(tab["rank"].notna().sum(axis=1), axis=0))
    s = pd.Series(px.index, index=px.index)
    ends = s.groupby(px.index.to_period("M")).max()
    ends = ends[(ends >= D0) & (ends <= D1)].to_numpy()
    for h in (20, 60):
        fwd = px.apply(lambda c, h=h: c.dropna().shift(-h) / c.dropna() - 1).reindex(px.index)
        rows = []
        for t in ends:
            ok = liquid.loc[t] & terc.loc[t].notna() & fwd.loc[t].notna() & ret.loc[t].notna()
            f, sc, own = fwd.loc[t][ok], terc.loc[t][ok], ret.loc[t][ok]
            ot = np.ceil(3 * own.rank(pct=True))  # 1 = weakest third of own return, 3 = strongest
            for k in (1.0, 2.0, 3.0):
                g = f[ot == k].groupby(sc[ot == k]).mean()
                if {1.0, 3.0} <= set(g.index):
                    rows.append({"t": t, "own": k, "spread": g[1.0] - g[3.0]})
        dd = pd.DataFrame(rows)
        dd["year"] = pd.DatetimeIndex(dd["t"]).year
        pm = dd.groupby(["t"])["spread"].mean()  # average over own terciles per month-end
        py = pm.groupby(pd.DatetimeIndex(pm.index).year).mean()
        bo = dd.groupby("own")["spread"].mean()
        say(f"h {h}: mean {100 * pm.mean():+.2f}% (months + {int((pm > 0).sum())}/{len(pm)}; years + {int((py > 0).sum())}/{len(py)}) "
            f"by own tercile weak/mid/strong {' '.join(f'{100 * bo.get(k, np.nan):+.2f}%' for k in (1.0, 2.0, 3.0))}; by year "
            + " ".join(f"{y}:{100 * v:+.1f}" for y, v in py.items()))

    say("\n== halves: 2018-2020 (IDX-IC did not exist yet) and 2021-2026")
    for stem in PARENTS:
        parts = []
        for tag in ("P", "S3", "S5"):
            ts = design(stem, tag)
            parts.append(f"{tag} 2018-20 {exp([t['r'] for t in ts if year(t) <= 2020])} / 2021-26 "
                         f"{exp([t['r'] for t in ts if year(t) >= 2021])}")
        say(f"{stem}: " + " | ".join(parts))

    (OUT / "attack.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
