"""Nasdaq Day Book in shares for the paper accounts: the January weights (config/round23/nq_day_shares.json), made with the paper module's own
sessions, and the module's accounts played over 2020 to 2026 against the reviewer's returns. From the project folder:

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_nq_day_shares.py

Run it again in the first days of January 2028, with 2028 added to YEARS: 2027 comes from data/cache/nq_day_shares, where the paper accounts keep
every session they play. A full session missing in the files stops the script."""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "src"), str(HERE / "review_nq_shares")]
sys.dont_write_bytecode = True

from lemma.forwardtest import nq_day_book as nq
from lemma.forwardtest import nq_day_shares as m

YEARS = (2026, 2027)
RAW = HERE / "nq_shares/data"
COLS = ["time", "open", "high", "low", "close", "volume"]
GROUPS = (("band_QQQ", "band_SPY"), ("night_QQQ", "night_SPY"))


def sessions() -> dict[int, dict[date, dict]]:
    """{0: fills on time, 1: a minute late}: every session since 2017, as the module's `read` gives them. QQQ has five-minute bars before 2025,
    so a minute late starts there."""
    out: dict[int, dict[date, dict]] = {0: {}, 1: {}}

    def add(s: str, d: pd.DataFrame, lates: tuple[int, ...]) -> None:
        mi = nq.minutes(d)
        d = d[(mi >= nq.OPEN) & (mi < 965)]
        for day, b in d.groupby(d.index.tz_convert(nq.NY).date):
            for late in lates:
                if nq.kind(day) == "full":
                    if not (nq.minutes(b) == 960 + late).any():  # only nq_day_book's night reads this price
                        b = pd.concat([b, b.iloc[[-1]].set_axis([pd.Timestamp(f"{day} 16:0{late}", tz=nq.NY).tz_convert("UTC")])])
                    got = nq.session(b, late)
                else:
                    got = m.SimpleNamespace(open=float(b["open"].iloc[0]), last=float(b["close"].iloc[-1]))
                out[late].setdefault(day, {})[s] = got

    for s in m.PART:
        for y in range(2016, 2027):
            one = RAW / f"{s}_1m_{y}.parquet"
            d = pd.read_parquet(one if one.exists() else RAW / f"{s}_5m_{y}.parquet", columns=COLS)
            add(s, d.assign(time=pd.to_datetime(d["time"], utc=True)).set_index("time").sort_index(), (0, 1) if one.exists() and y > 2024 else (0,))
    for f in sorted(m.CACHE.glob("*.parquet")):
        if (day := date.fromisoformat(f.stem)) not in out[0]:
            for s, b in m.session_bars(day, 0.0).items():
                add(s, b, (0, 1))
    return out


def pieces(S: dict[date, dict], daily: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Each piece's own return a session at full size, one cent a share a side: what the January weights are measured on. Not a number = no trade day."""
    full, rows = [], {}
    before = None
    for d in sorted(S):
        row = {}
        if before and nq.kind(before) == "full":
            for s in m.PART:
                y, o = S[before][s], S[d][s].open
                vote = float((y.close[m.VOTE] < y.close[m.LOOKS]).mean())
                off, div = m.official(daily, s, before, y.close[-1]), daily[s]["div"].get(pd.Timestamp(d), 0.0)
                row[f"night_{s}"] = vote * ((o + m.KEEP * div) / off - 1 - 2 * m.DAY_SLIP / o)
        if nq.kind(d) == "full":
            if len(full) > nq.LOOK:
                for s in m.PART:
                    t, x = m.day_trades(s, d, full[-nq.LOOK:], S.__getitem__, daily), S[d][s]
                    fill = np.r_[x.fill[:-1], m.official(daily, s, d, x.close[-1])]
                    row |= {f"{p}_{s}": nq.points(t[p], fill, m.DAY_SLIP) / x.open for p in ("band", "fade")}
            full.append(d)
        rows[pd.Timestamp(d)], before = row, d
    return pd.DataFrame.from_dict(rows, orient="index").sort_index()


def january(X: pd.DataFrame, year: int) -> dict[str, float]:
    """Mean / variance on all earlier years, negatives 0, bands and nights each sharing 1; the fades that paid share 1 equally."""
    p = X[X.index.year < year]
    s, w = (p.mean() / p.var(ddof=0)).clip(lower=0), {}
    for g in GROUPS:
        w |= {c: float(s[c] / s[[*g]].sum()) for c in g}
    good = [c for c in ("fade_QQQ", "fade_SPY") if s[c] > 0]
    return w | {c: (1 / len(good) if c in good else 0.0) for c in ("fade_QQQ", "fade_SPY")}


def account(S: dict[date, dict], daily: dict[str, pd.DataFrame], night: bool, eq0: float, first: date, his=None) -> pd.Series:
    """The module's account. With `his` fees it is played as he played it: every day the same money, at a share price of $680."""
    L = {**m.sb.BLANK, "equity": eq0, "peak": eq0, "positions": {}, "trades": [], "days": []}
    out, fee = {}, m.fee
    for d in sorted(S):
        if d < first:
            continue
        if his:
            k = 680 / S[d][m.HELD].open
            L["equity"] = L["peak"] = eq0 / k
            m.fee = lambda n, price, sell, slip, d=d, k=k: his(n, 680, pd.Timestamp(d), sell, slip) / k
        e = L["equity"]
        m.play(L, d, S.__getitem__, daily, night)
        out[pd.Timestamp(d)] = L["equity"] / e - 1
    m.fee, account.ledger = fee, L
    return pd.Series(out)


def line(name: str, r: pd.Series) -> None:
    e = (1 + r).cumprod()
    print(name.ljust(52), f"{(e.iloc[-1] ** (252 / len(r)) - 1) * 100:5.1f}% a year, Sharpe {r.mean() / r.std() * 252 ** .5:.2f}, worst fall {(1 - e / np.maximum(e.cummax(), 1)).max() * 100:.1f}% |",
          {int(a): round(float((1 + g).prod() - 1) * 100, 1) for a, g in r.groupby(r.index.year)}, flush=True)


if __name__ == "__main__":
    S = sessions()
    days = sorted(S[0])
    want, d = [], days[0]
    while d <= days[-1]:
        want.append(d)
        d = m.session(d, 1)
    print("sessions", len(days), "| the module's calendar has the same days:", want == days)
    daily = m.sb.yahoo([*m.PART], pd.Timestamp(days[0]))
    for s, f in daily.items():
        if (t := pd.Timestamp(days[-1])) not in f.index and nq.kind(days[-1]) == "half":  # Yahoo's close can come a day late; none is used after a half session
            daily[s] = pd.concat([f, pd.DataFrame({"close": S[0][days[-1]][s].last, "div": 0.0}, [t])])
    X = pieces(S[0], daily)
    W = {str(y): january(X, y) for y in range(2020, max(YEARS) + 1)}
    note = (f"Bands and nights by mean over variance of each piece's return on all earlier years from 2017; the fades that paid share 1 equally. "
            f"{max(YEARS)} was chosen on data to {days[-1]}.")
    rows = ",\n".join(f'  "{y}": {json.dumps({k: round(v, 6) for k, v in W[str(y)].items()})}' for y in YEARS)
    m.CONFIG.write_text(f'{{"note": {json.dumps(note)},\n "weights": {{\n{rows}\n }}}}\n', encoding="utf-8")
    print(m.CONFIG.read_text(encoding="utf-8"))
    m.config.cache_clear()
    m.config()["weights"] = W  # the replay needs the older years too

    import rebuild as rb
    P, V = rb.run(13500, night=False, Q=rb.GQ, S=rb.GS, ret=True)[1:]
    names = {"band_QQQ": "bQ", "band_SPY": "bS", "fade_QQQ": "fQ", "fade_SPY": "fS", "night_QQQ": "nQ", "night_SPY": "nS"}
    his = pd.DataFrame({a: V[b] for a, b in names.items()}, rb.GQ["d"])
    print("pieces, largest gap to the reviewer:", {c: float((X[c].reindex(his.index) - his[c]).abs().max().round(9)) for c in names},
          "| days only one of us has:", int((X[[*names]].reindex(his.index).isna() != his.isna()).sum().sum()))
    print("band and night weights 2020-26, largest gap:", max(abs(W[str(y)][a] - P[y][names[a]]) for y in P for g in GROUPS for a in g))

    csv = lambda f: pd.read_csv(HERE / f, index_col=0, parse_dates=True).iloc[:, 0]
    for name, night, eq, files in (("day half", False, 13_500, {"his code, the lab's three readings": "review_nq_shares/data/day_lab_reading.csv",
                                                               "his own reading": "review_nq_shares/returns_day_half_on_top_rebuilt.csv",
                                                               "the lab": "nq_shares/returns_day_half_on_top.csv"}),
                                   ("whole book", True, 25_000, {"his own reading": "review_nq_shares/returns_nasdaq_day_shares_rebuilt.csv",
                                                                 "the lab": "nq_shares/returns_nasdaq_day_shares.csv"})):
        r = account(S[0], daily, night, eq, date(2020, 1, 1), rb.fees)
        line(f"{name}, ${eq:,}, played his way", r)
        for who, f in files.items():
            h = csv(f)
            gap = ((r - h).dropna() * 1e4).abs()
            print(f"   against {who}: {len(gap)} days, correlation {r.corr(h):.5f}, largest day {gap.max():.2f} bp, mean {gap.mean():.4f} bp, days over 0.1 bp {(gap > .1).sum()}")
            line(f"   {who}", h)
    line("whole book, $10,000, played his way", account(S[0], daily, True, 10_000, date(2020, 1, 1), rb.fees))
    for name, b, night in (("day half", m.DAY, False), ("whole book", m.WHOLE, True)):
        line(f"{name}, the paper account from 2020, on time", account(S[0], daily, night, b.equity0, date(2020, 1, 1)))
        for late in (0, 1):  # QQQ's one-minute bars start in January 2025 and the rule looks 15 sessions back
            line(f"{name}, the paper account from February 2025, {'a minute late' if late else 'on time'}",
                 account(S[late], daily, night, b.equity0, date(2025, 2, 3)))
    print(*account.ledger["days"][-4:], sep="\n")
