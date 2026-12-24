"""Nasdaq Day Book for the paper account: the January weights (config/round22/nq_day_book.json), made with the paper module's own sessions, and the
module's account played over 2020 to 2026 against the reviewer's returns. From the project folder:

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_nq_day_book.py

Run it again in the first days of January 2028, with 2028 added to YEARS: 2027 comes from data/cache/nq_day_book, where the paper account keeps
every session it plays. A full session missing in the files stops the script (`fetch=True` in `history` asks LSE for it, two calls a session)."""
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "src"), str(HERE / "review_nq_day")]
sys.dont_write_bytecode = True

from lemma.forwardtest import nq_day_book as nq

YEARS = (2026, 2027)
CLOSED = ["2018-12-05", "2025-01-09"]  # state funerals: New York shut on days the holiday rules do not know
PIECES = [f"{p}_{m}" for m in nq.MARKETS for p in ("band", "orb", "night", "fade")]
COLS = ["time", "open", "high", "low", "close", "volume"]


def raw(m: str) -> dict[date, pd.DataFrame]:
    """{day: minutes from 09:30 to 16:04} of one market: the research files, the lab's fresh file, then what the paper account kept."""
    files = [*sorted((ROOT / "data/cache/lit_amd/raw").glob(f"{m}_1m_*.parquet")), HERE / f"nq_day/data/sealed/{m}_1m_fresh.parquet"]
    out: dict[date, pd.DataFrame] = {}
    for f in files:
        d = pd.read_parquet(f, columns=COLS).drop_duplicates("time").set_index("time").sort_index()
        mi = nq.minutes(d)
        d = d[(mi >= nq.OPEN) & (mi < 965)]
        out |= {k: g for k, g in d.groupby(d.index.tz_convert(nq.NY).date) if k not in out}
    for f in sorted(nq.CACHE.glob("*.parquet")):
        if (k := date.fromisoformat(f.stem)) not in out:
            out[k] = nq.session_bars(k, time.time())[m]
    return out


def history(fetch: bool = False) -> tuple[list[date], dict[int, dict[date, dict[str, nq.Session]]]]:
    """Every full session since 2017 by the paper module's calendar, with fills on time (0) and a minute late (1)."""
    bars = {m: raw(m) for m in nq.MARKETS}
    days, last, d = [], max(bars["NQ"]), date(2016, 12, 31)
    while (d := nq.full(d, 1)) <= last:
        days.append(d)
    half = {d for d in bars["NQ"] if (nq.minutes(bars["NQ"][d]) < 960).sum() < nq.MIN_BARS and (nq.minutes(bars["NQ"][d]) < 960).any()}
    print("sessions", len(days), "| the calendar's half days are the data's:", half == {d for d in bars["NQ"] if nq.kind(d) == "half"})
    for d in days:
        for m, got in bars.items():
            if d not in got and fetch:
                got[d] = nq.session_bars(d, time.time())[m]
            nq.check(m, d, got[d], time.time())
    return days, {late: {d: {m: nq.session(bars[m][d], late) for m in bars} for d in days} for late in (0, 1)}


def rolls(S: dict[date, dict[str, nq.Session]], days: list[date]) -> dict[str, dict]:
    """The contract changes by the paper module's own search. Low rates made many too small to stand out before mid 2022: there the guard is off."""
    w = pd.read_parquet(ROOT / "data/cache/brief/week_daily.parquet", columns=["NQ", "ES"]).rename(columns={"NQ": "^NDX", "ES": "^GSPC"})
    w.index = pd.to_datetime(w.index).tz_localize(None).normalize()
    out, unclear = {}, []
    for f in sorted({x for d in days if (x := nq.expiry(d))}):
        if f == date(2020, 3, 20):  # the reviewer leaves March 2020 out: that week moved 10% a day
            out[str(f)] = {m: ["2020-03-16", 0.0] for m in nq.MARKETS}
            continue
        if not (set(nq.roll_days(f)) <= set(days)) or nq.full(f, -1) not in S or nq.full(nq.roll_days(f)[0], -1) not in S:
            continue
        try:
            out[str(f)] = nq.find_roll(f, S.__getitem__, w)
        except RuntimeError as e:
            unclear.append(str(e))
            clear, nq.CLEAR = nq.CLEAR, 0
            out[str(f)] = nq.find_roll(f, S.__getitem__, w)
            nq.CLEAR = clear
    print("contract changes", len(out), "| not clear:", *unclear, sep="\n  ")
    return out


def pieces(days: list[date], S: dict[date, dict[str, nq.Session]], R: dict[str, dict]) -> pd.DataFrame:
    """Each piece's own return a session, at full size: what the January weights are measured on."""
    L, rows = {"rolls": R}, []
    for i, d in enumerate(days):
        row = dict.fromkeys(PIECES, 0.0)
        jump = nq.jumps(L, d, S.__getitem__)
        for m, k in nq.MARKETS.items():
            s = S[d][m]
            side, entry, out = s.orb
            row[f"orb_{m}"] = (side * (out - entry) - 2 * k.cost) / s.open if side else 0.0
            if i and next(nq.walk(days[i - 1], 1)) == d and (y := S[days[i - 1]][m]).share:
                row[f"night_{m}"] = y.share * (s.open / np.exp(jump[m]) / y.night - 1 - 2 * k.cost / y.night)
            if i >= nq.LOOK:
                t = nq.day_trades(s, [S[x][m] for x in days[i - nq.LOOK:i]], jump[m], nq.jumps(L, days[i - 1], S.__getitem__)[m])
                for p in ("band", "fade"):
                    row[f"{p}_{m}"] = nq.points(t[p], s.fill, k.cost) / s.open
        rows.append(row)
    return pd.DataFrame(rows, pd.to_datetime(days))


def january(X: pd.DataFrame, year: int) -> dict[str, float]:
    """Mean / variance on all earlier years, negatives 0: day pieces share 1x, nights share 1x, fades with a positive past share 1x equally."""
    p = X[X.index.year < year]
    s, w = (p.mean() / p.var()).clip(lower=0).fillna(0), dict.fromkeys(PIECES, 0.0)
    for group in (["band_NQ", "band_ES", "orb_NQ", "orb_ES"], ["night_NQ", "night_ES"]):
        w |= {c: float(s[c] / s[group].sum()) for c in group}
    good = [c for c in ("fade_NQ", "fade_ES") if p[c].mean() > 0]
    return w | {c: 1 / len(good) for c in good}


def account(days: list[date], S: dict[date, dict[str, nq.Session]], R: dict[str, dict], first: int, whole=np.round) -> pd.Series:
    L = nq.BLANK | {"equity": 1e5, "peak": 1e5, "rolls": R, "positions": {}, "trades": [], "days": []}
    for d in [d for d in days if d.year >= first]:
        nq.play(L, d, S.__getitem__, whole)
    e = pd.Series([1e5, *(x["equity"] for x in L["days"])])
    account.ledger = L
    return pd.Series(e.pct_change().to_numpy()[1:], pd.to_datetime([x["day"] for x in L["days"]]))


def line(name: str, r: pd.Series) -> None:
    e = (1 + r).cumprod()
    y = (r.index[-1] - r.index[0]).days / 365.25
    print(name.ljust(46), f"{(e.iloc[-1] ** (1 / y) - 1) * 100:5.1f}% a year, Sharpe {r.mean() / r.std() * 252 ** .5:.2f}, worst fall {(1 - e / np.maximum(e.cummax(), 1)).max() * 100:.1f}% |",
          {int(a): round(((1 + g).prod() - 1) * 100, 1) for a, g in r.groupby(r.index.year)})


if __name__ == "__main__":
    out = ROOT / "config/round22/nq_day_book.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        out.write_text(json.dumps({"closed": CLOSED, "weights": {}}), encoding="utf-8")
    days, S = history()
    R = rolls(S[0], days)
    X = pieces(days, S[0], R)
    W = {str(y): january(X, y) for y in range(2020, max(YEARS) + 1)}
    note = (f"Weights by mean over variance of each piece's return on all earlier years from 2017, the reviewer's accounting. 2027 was chosen on data "
            f"to {days[-1]}." if days[-1].year == max(YEARS) - 1 else "")
    rows = ",\n".join(f'  "{y}": {json.dumps({k: round(v, 6) for k, v in W[str(y)].items()})}' for y in YEARS)
    out.write_text(f'{{"note": {json.dumps(note)},\n "closed": {json.dumps(CLOSED)},\n "weights": {{\n{rows}\n }}}}\n', encoding="utf-8")
    print(out.read_text(encoding="utf-8"))

    nq.config.cache_clear()
    nq.config()["weights"] = W  # the replay needs the older years too
    import rebuild as rb
    Z = rb.panel()[PIECES]
    w = rb.weights(Z, range(2020, 2027))
    print("pieces on time, largest gap to the reviewer:", (X.loc[Z.index] - Z).abs().max().round(9).to_dict())
    print("weights 2020-26, largest gap:", float(np.abs(pd.DataFrame(W).T.loc[w.index.astype(str), PIECES].to_numpy() - w[PIECES].to_numpy()).max()))
    X1, Z1 = pieces(days, S[1], R), rb.panel(minute=True, late_night=True)[PIECES]
    gap = (X1.loc[Z1.index] - Z1).abs()
    print("pieces a minute late, largest gap:", gap.max().round(6).to_dict(), "| sessions over 1 bp:", (gap > 1e-4).sum().to_dict())
    print("opening range a year, mine and his, %:", {c: (round(X1[c].mean() * 25200, 2), round(Z1[c].mean() * 25200, 2)) for c in ("orb_NQ", "orb_ES")})
    his = {k: pd.read_csv(HERE / f"review_nq_day/{f}.csv", index_col=0, parse_dates=True).ret for k, f in
           (("whole contracts on time", "returns_nasdaq_day_book"), ("fractions a minute late", "returns_nasdaq_day_book_1min_late"))}
    for late, whole, name in ((0, np.round, "whole contracts on time"), (0, lambda a: a, "fractions on time"), (1, lambda a: a, "fractions a minute late"),
                              (1, np.round, "whole contracts a minute late")):
        r = account(days, S[late], R, 2020, whole)
        line(name, r)
        line("   2023 on", r["2023":])
        if name in his:
            gap = (r - his[name]) * 1e4
            print(f"   against his: correlation {r.corr(his[name]):.5f}, largest day {gap.abs().max():.2f} bp, mean {gap.mean():.4f} bp")
            line("   his", his[name])
    line("whole contracts a minute late, from 2026", account(days, S[1], R, 2026))
    line("fractions a minute late, from 2026", account(days, S[1], R, 2026, lambda a: a))
    print(*account.ledger["days"][-7:], sep="\n")
