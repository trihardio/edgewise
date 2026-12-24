"""Crash Net, average of 12: makes the test's fixture from the reviewer's own fills and bars, plays other crashes the same way, and
measures over all years what the live account does differently (a place is free one bar after a resting sell, not in the same bar).

From the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_crash_net_all.py [fixture] [years]
"""
import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE / "review_paper_gap"), str(ROOT / "tests"), str(ROOT / "src")]

import cn_sim as C
import pytest
import test_crash_net_all as T
from cn_build import P

EPOCH = int(C.DAYS[0].timestamp()) // 900
# start: (bars, bars in which fills are compared; the last one has a day to be sold in). No fill of a 00:00 bar: the account still has the
# list of the day before then
WINDOWS = {"2025-10-10 20:00": (114, 16), "2021-05-19 08:00": (162, 64), "2024-08-05 00:15": (192, 95), "2026-07-21 00:15": (192, 95)}


def play(B, h, k, first=None, last=None, wait=1):
    """cn_sim's Book.run for one of the twelve. wait: bars after a resting sell before its place is free."""
    ok = (B.rk <= k) & np.isin(B.m, (5, 7, 10, 14))
    e = np.flatnonzero(ok if first is None else ok & (B.bar >= first) & (B.bar < last))
    x, a, b, tot = (v[e] for v in B.o[h, 1])
    sold = B.first[e] < 1 + 4 * h
    busy, keep = {}, np.zeros(len(e), bool)
    for i, (slot, t, end) in enumerate(zip(B.slot[e].tolist(), B.bar[e].tolist(), (x + wait * sold).tolist(), strict=True)):
        if busy.get(slot, -1) <= t:
            keep[i], busy[slot] = True, t + end
    return e[keep], x[keep], a[keep], b[keep], tot[keep]


def daily(B, wait):
    out = np.zeros(C.N + 2)
    for _, h, k, *_ in C.TWELVE:
        e, _, a, b, _ = play(B, h, k, wait=wait)
        out += (np.bincount(B.day[e], a, C.N + 2) + np.bincount(B.day[e] + 1, b, C.N + 2)) / (4 * k) / 12
    return pd.Series(out[:C.N], C.DAYS)


def pack(B, start, n, buys):
    """The bars of every coin on the lists of these days, the lists, funding, and the reviewer's trades of the twelve versions."""
    t0 = pd.Timestamp(start, tz="UTC")
    first = int(t0.timestamp()) // 900
    lo, hi = first - EPOCH, first - EPOCH + buys
    U = pd.read_parquet(C.D / "cn_days.parquet", filters=[("day", ">=", t0.normalize()), ("day", "<=", t0 + pd.Timedelta(minutes=15 * (buys - 1)))])
    lists = {str(d): {} for d in range(first // 96, (first + n) // 96 + 1)}  # nothing is bought after the window
    lists |= {str(int(d.timestamp()) // 86_400): dict(zip(g.sort_values("rk").sym, g.sort_values("rk").v, strict=True)) for d, g in U.groupby("day")}
    lots, worst = [], np.zeros(n)
    for _, h, k, *_ in C.TWELVE:
        w = 1 / (4 * k) / 12
        for e, x, r in zip(*(v.tolist() for v in np.array(play(B, h, k, lo, hi), object)[[0, 1, 4]]), strict=True):
            i, gapped = int(B.bar[e]) - lo, bool(B.first[e] == x and B.px[e, x] > B.M.lim[e] + .8 * (B.M.ref[e] - B.M.lim[e]))
            lots.append([B.M.sym[e], int(B.m[e]), i + first, h, k, float(B.F[e]), i + first + int(x), float(r), w, gapped])
            low = np.nan_to_num(B.lo[e, :x], nan=1e9) / B.F[e] - 1
            worst[i:i + x] += w * np.minimum(low, 1e3)[:n - i]
            worst[i + x:] += w * r
    syms = sorted({s for v in lists.values() for s in v})
    span, bars, funding = pd.date_range(t0, periods=n, freq="15min"), np.full((n, len(syms), 4), np.nan, np.float32), []
    for j, s in enumerate(syms):
        d = pd.read_parquet(P / f"15m/{s}.parquet", columns=["open", "high", "low", "close"])
        bars[:, j] = d.reindex(span).to_numpy(np.float32)
        r = pd.read_parquet(P / f"funding/{s}.parquet").rate if (P / f"funding/{s}.parquet").exists() else pd.Series(dtype=float)
        if len(r):
            r.index = r.index.round("s").floor("15min")
            funding += [[s, int(t.timestamp()), float(x)] for t, x in r.loc[span[0]:span[-1]].items() if x]
    meta = {"first": first, "n": n, "buys": buys, "syms": syms, "lists": lists, "funding": funding, "want": lots, "worst_pct": round(-100 * float(worst.min()), 2)}
    return {"bars": bars, "meta": json.dumps(meta)}


def show(start, z):
    with pytest.MonkeyPatch.context() as mp, tempfile.TemporaryDirectory() as d:
        f, slow = T.account(mp, Path(d), z), 0.0
        for x in range(f.m["first"], f.m["first"] + f.m["n"]):
            t1 = time.time()
            L = f.look(x)
            slow = max(slow, time.time() - t1)
            assert L["error"] is None, L["error"]
        size = (Path(d) / T.ca.FILE).stat().st_size
    want, got = T.compare(f)
    both = set(want) & set(got)
    gap = max((abs(got[k]["ret_pct"] / 100 - want[k][2]) for k in both if not want[k][4]), default=0)
    print(f"{start}: his lots {len(want)}, the account's {len(got)}, the same {len(both)}, largest difference in return {100 * gap:.4f} points; "
          f"they made {100 * sum(r * w for _, _, r, w, _ in want.values()):+.2f}% against {T.made(f):+.2f}%; lowest inside "
          f"-{f.m['worst_pct']}% against -{L['worst_pct']}%; "
          f"slowest look {slow:.2f} s, ledger {size // 1000} KB, killed {L['killed']}", flush=True)


if __name__ == "__main__":
    B = C.Book()
    for start, (n, buys) in WINDOWS.items():
        z = pack(B, start, n, buys)
        if start.startswith("2025") and "fixture" in sys.argv:
            T.FIX.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(T.FIX, **z)
            print(T.FIX.stat().st_size, "bytes")
        show(start, z)
    for wait in (0, 1) if "years" in sys.argv else ():
        x = daily(B, wait)
        print(f"place free {wait} bars after a resting sell:", C.stat(x), C.yrs(x))
