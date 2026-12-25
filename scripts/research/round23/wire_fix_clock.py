"""Fix Clock for the paper account: the January choice of versions and Tokyo's bank holidays (config/round23/fix_clock.json), and the module played over
2009 to 2026 against the reviewer's returns. From the project folder:

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_fix_clock.py

The reviewer's tables end on 11 December 2026. Later trade days come from the paper module itself: data/cache/fix_clock has the days the account played,
the others are fetched (a day takes up to nine requests; Dukascopy often answers 503, then run it again). Run it in the first days of January 2027, when
30 and 31 December are in, and each January after that with the new year added to YEARS and its holidays to HOLIDAYS."""
import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import httpx
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "src"), str(HERE / "review_wildcard")]
sys.dont_write_bytecode = True

import rebuild as rb  # the reviewer's

from lemma.forwardtest import fix_clock as fc

YEARS = (2026, 2027)
LAST = date(2026, 12, 11)  # the reviewer's last prices
HOLIDAYS = {2026: "0112 0211 0223 0320 0429 0504 0505 0506 0720 0811 0921 0922 0923 1012 1103 1123",  # wildcard/holidays_jp.py, which the reviewer found right
            2027: "0111 0211 0223 0322 0429 0503 0504 0505 0719 0811 0920 0923 1011 1103 1123"}
PIECES = {"up": ("L", 3, 8), "down": ("S", 3, 8), "shut": ("H", 3, 8), "before": ("A", 5, None), "after": ("B", 3, None)}  # versions, how many, years back


def zones(day: date) -> list[str]:
    return [fc.TOKYO] * (not {"up", "shut"}.isdisjoint(fc.pieces(day))) + [fc.LONDON] * ("before" in fc.pieces(day))


def newer() -> list[date]:
    """Trade days after the reviewer's tables that are over by now."""
    d, out = LAST, []
    while time.time() >= fc.first_try(d := d + timedelta(days=1)):
        out += [d] if fc.pieces(d) else []
    return out


def patient(day: date, zone: str) -> dict:
    """Dukascopy refuses for minutes at a time; what it gave is kept, so each try gets further."""
    for left in range(40, -1, -1):
        try:
            return fc.quotes(day, zone)
        except (RuntimeError, httpx.HTTPError) as e:
            print(day, zone, type(e).__name__, str(e)[:100], flush=True)
            if not left:
                raise
            time.sleep(15)


def versions(q: dict[str, dict[str, list[float]]], day: date) -> dict[tuple, float]:
    """Every version of a day's pieces, by the module's own arithmetic: one version is a choice of one."""
    out = {}
    month = fc.month_move(day) if "before" in fc.pieces(day) else 0.0
    keep = fc.config()["picks"].get(str(day.year))
    for piece in fc.pieces(day):
        for c in rb_columns[piece]:
            fc.config()["picks"][str(day.year)] = {p: [c[-2:]] if p == piece else [] for p in PIECES}
            try:
                out[piece, c] = sum(fc.fill(leg, q[leg.zone][leg.pair])[2] for leg in fc.legs(day, month, turn=None))
            except RuntimeError as e:  # a minute neither source has: no trade for this version that day, as in the reviewer's tables
                print(day, piece, c, e, flush=True)
    fc.config()["picks"][str(day.year)] = keep
    return out


OPENING = 2e-4  # at 08:00:00 Tokyo real quotes were about 2 bp wider than the test's minute average (five pay days, December 2026)


def choose(V: dict[str, pd.DataFrame], days: list[date]) -> dict[int, dict]:
    """The best versions of each January. The reviewer's top() goes by his own calendar, so that must reach the last new day."""
    his = rb.days, rb.yr
    rb.days = pd.bdate_range(his[0][0], max([his[0][-1], *map(pd.Timestamp, days)]))
    rb.yr = rb.days.year.values
    picks = {y: {} for y in range(2009, max(YEARS) + 1)}
    for p, (k, n, back) in PIECES.items():
        for y, chosen in rb.top(V[k].reindex(rb.days), n, 2009, max(YEARS), back)[1].items():
            picks[y][p] = [list(V[k].columns[i][-2:]) for i in chosen]
        if p == "up":  # from 2027 on the choice pays the spread that was measured; earlier years stay as reviewed
            real = V[k].copy()
            early = [c for c in real if c[-2] == "08:00"]
            real[early] = real[early].where(real[early].isna() | (real[early] == 0), real[early] - OPENING)
            for y, chosen in rb.top(real.reindex(rb.days), n, 2009, max(YEARS), back)[1].items():
                if y >= 2027:
                    picks[y][p] = [list(real.columns[i][-2:]) for i in chosen]
    rb.days, rb.yr = his
    return picks


def replay(V: dict[str, pd.DataFrame], picks: dict[int, dict]) -> None:
    """The module's legs() and fill() on the reviewer's prices and yearly spreads, with the choice of each year."""
    zone = {fc.TOKYO: {"USDJPY": (rb.rd("tk_USDJPY"), rb.spread_tab(rb.rd("dtk_USDJPY"), rb.rd("stk_USDJPY"), rb.tag.notna()),
                                  rb.spread_tab(rb.rd("dtk_USDJPY"), rb.rd("stk_USDJPY"), ~rb.bank.values))},
            fc.LONDON: {p: (rb.rd("ln_" + p), rb.spread_tab(rb.rd("dln_" + p), rb.rd("sln_" + p), rb.rank <= 2)) for p in fc.PAIRS}}
    month, cfg = rb.mtd(), fc.config()
    keep = {k: dict(v) for k, v in cfg.items() if isinstance(v, dict)}
    for y in range(2009, 2027):
        cfg["holidays"][str(y)] = [str(d.date()) for d in rb.days[(rb.yr == y) & ~rb.bank.values]]
        cfg["picks"][str(y)] = picks[y]
    out = {}
    for d in rb.days[(rb.yr >= 2009) & (rb.days <= pd.Timestamp(LAST))]:
        out[d] = [0.0] * 4
        for i, (turn, mult) in enumerate(((None, 1), (fc.TURN, 1), (fc.TURN, 2), ("09:55", 1))):
            for leg in fc.legs(d.date(), 0.0 if np.isnan(month[d]) else month[d], turn):
                px, sp = zone[leg.zone][leg.pair][0], zone[leg.zone][leg.pair][2 if leg.piece == "shut" else 1]
                q = {t: [px.at[d, t], sp.at[d, t] * mult] if px.at[d, t] > 0 else None for t in {*leg.ins, *leg.outs}}
                if all(q.values()):
                    out[d][i] += fc.fill(leg, q)[2] - (mult - 1) * abs(leg.size) * 2 * fc.FEE
    mine = pd.DataFrame(out, index=["own minutes", "turn 09:54", "turn 09:54, 2x costs", "turn 09:55"]).T
    ref = pd.read_csv(HERE / "review_wildcard/returns_fix_clock_as_coded.csv", index_col=0, parse_dates=True).ret
    lab = pd.read_csv(HERE / "wildcard/returns_fix_clock.csv", index_col=0, parse_dates=True).ret
    gap = (mine["own minutes"] - ref).abs()
    print("days that differ:", *(f"{d.date()} {1e4 * (mine['own minutes'][d] - ref[d]):+.1f} bp" for d in gap.index[gap > 1e-5]))
    print(f"days {len(ref)}, traded {(ref != 0).sum()} there and {(mine['own minutes'] != 0).sum()} here; largest gap {gap.max():.2e} on {gap.idxmax().date()}, "
          f"over 0.1 bp on {(gap > 1e-5).sum()} days; correlation {mine['own minutes'].corr(ref):.6f}; with the lab's file {mine['own minutes'].corr(lab.reindex(ref.index).fillna(0)):.3f}")
    rb.stats(ref, "the reviewer, as coded")
    for c in mine:
        rb.stats(mine[c], c)
        print("   ", rb.years(mine[c]))
    cfg |= keep


if __name__ == "__main__":
    fc.config.cache_clear()
    if not fc.CONFIG.exists():
        fc.CONFIG.parent.mkdir(parents=True, exist_ok=True)
        fc.CONFIG.write_text('{"holidays": {}, "picks": {}}', encoding="utf-8")
    cfg = fc.config()
    cfg["holidays"] |= {str(y): sorted({f"{y}-{x[:2]}-{x[2:]}" for x in v.split()} | {f"{y}-{x}" for x in ("01-01", "01-02", "01-03", "12-31")})
                        for y, v in HOLIDAYS.items()}
    rb.SETS.clear()
    rb.SETS["all"] = [5, 10, 15, 20, 25, 0]
    V = rb.book(1)[2]
    rb_columns = {p: list(V[k].columns) for p, (k, _, _) in PIECES.items()}
    print("days after the reviewer's tables:", *(days := newer()))
    for d in days:
        row = versions({z: patient(d, z) for z in zones(d)}, d)
        for (p, c), x in row.items():
            V[PIECES[p][0]].loc[pd.Timestamp(d), c] = x
    picks = choose(V, days)
    replay(V, picks)
    through = str(max([LAST, *days]))
    cfg["picks"] = {str(y): picks[y] for y in YEARS}
    cfg["made"] = {"on": str(date.today()), "prices_to": through}
    fc.CONFIG.write_text(json.dumps(cfg) + "\n", encoding="utf-8")
    print(json.dumps(cfg["picks"]))
