"""Do minutes-to-2-hours crypto trades clear their cost? 15m bars, coins while they are among the 40 most traded.

DESIGN YEARS ONLY (2021-2023): 2024 on is not loaded. Signal on a closed 15m bar, entry at the next bar's open.
A: how far price moves in the hold against the round-trip cost. B: factor map, top fifth minus bottom fifth.
C: single trades after an extreme bar (3+ sigma), traded with and against the move, cost per coin class.
Samples are one hold apart, so they do not overlap."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "round16/p2_data"), str(HERE.parents[1] / "round16/p2_crypto")]
import lib  # noqa: E402
import panel  # noqa: E402

A, Z = pd.Timestamp("2021-01-01", tz="UTC"), pd.Timestamp("2024-01-01", tz="UTC")
months = pd.period_range("2021-01", "2023-12", freq="M")
mem = {str(m): [s for e, s in panel.members(str(m), "1-40") if e == "binance"] for m in months}
syms = sorted({s for v in mem.values() for s in v} | {"BTCUSDT"})
idx = pd.date_range(A, Z, freq="15min", inclusive="left")
F = {k: np.full((len(idx), len(syms)), np.nan, np.float32) for k in ("open", "close", "quote_volume", "taker")}
for j, s in enumerate(syms):
    d = panel.load(s, "15m", "binance")
    d = d[(d.index >= A) & (d.index < Z)].reindex(idx)
    for k in F:
        F[k][:, j] = d[k].to_numpy(np.float32)
U = np.zeros((len(idx), len(syms)), bool)
mk = idx.tz_localize(None).to_period("M").astype(str).to_numpy()
for m, v in mem.items():
    U[np.ix_(mk == m, [syms.index(s) for s in v])] = True
df = lambda a: pd.DataFrame(a, copy=False)  # noqa: E731
C, O, Q, T = (df(F[k]) for k in ("close", "open", "quote_volume", "taker"))
r = C.pct_change(fill_method=None)
sd = r.rolling(672, min_periods=300).std().shift(1)
btc = syms.index("BTCUSDT")
Fs = {"last 15m move": r, "last 1h move": C.pct_change(4, fill_method=None), "last 4h move": C.pct_change(16, fill_method=None),
      "taker flow 15m": T, "taker flow 1h": T.rolling(4).mean(), "taker flow 4h": T.rolling(16).mean(),
      "volume burst": Q / Q.rolling(96, min_periods=60).median(), "lag behind BTC": r.rsub(r[btc], axis=0)}
cost = np.array([2 * (lib.FEE["binance"] + lib.SLIP[lib.coin_class(s)]) for s in syms], np.float32)
odd = np.asarray(idx.quarter % 2 == 1)
name = {1: "15m", 2: "30m", 4: "1h", 8: "2h"}
print(f"{len(syms)} coins, {int(U.sum(1).mean())} a bar; round trip: majors {cost[btc]*100:.2f}%, alts {np.median(cost)*100:.2f}%")
print("A. hold | median move BTC / typical alt | win rate a 1:1 trade needs, BTC / alt")
Y = {}
for h in name:
    y = (O.shift(-1 - h) / O.shift(-1) - 1).to_numpy(np.float32)
    Y[h] = y
    a = np.abs(np.where(U, y, np.nan))
    mb, ma, eb, ea = np.nanmedian(a[:, btc]), np.nanmedian(np.delete(a, btc, 1)), np.nanmean(a[:, btc]), np.nanmean(np.delete(a, btc, 1))
    print(f"  {name[h]:4} {mb*100:.2f}% / {ma*100:.2f}% | {50+50*cost[btc]/eb:.0f}% / {50+50*np.median(cost)/ea:.0f}%")
print("B. best factors: gross % a pair (long top fifth, short bottom fifth), t, odd / even quarters; pair cost 0.60% in full")
rows = []
for h in name:
    pick = np.arange(700, len(idx) - h - 2, h)
    y = np.where(U, Y[h], np.nan)[pick]
    for k, f in Fs.items():
        x = np.where(np.isfinite(y), f.to_numpy(np.float32)[pick], np.nan)
        rk = df(x).rank(axis=1, pct=True).to_numpy()
        g = np.nanmean(np.where(rk > .8, y, np.nan), 1) - np.nanmean(np.where(rk <= .2, y, np.nan), 1)
        ok = np.isfinite(g)
        rows.append((name[h], k, np.nanmean(g) * 100, np.nanmean(g) / np.nanstd(g) * ok.sum() ** .5, np.nanmean(g[odd[pick]]) * 100, np.nanmean(g[~odd[pick]]) * 100))
t = pd.DataFrame(rows, columns=["hold", "fact", "gross", "t", "odd", "even"])
t.to_csv(HERE / "map15.csv", index=False)
for h, g in t.groupby("hold", sort=False):
    for q in g.reindex(g.gross.abs().sort_values(ascending=False).index).head(3).itertuples():
        print(f"  {h:4} {q.fact:15} {q.gross:+.3f}% t{q.t:+6.1f} odd {q.odd:+.3f} even {q.even:+.3f}")
print("C. after a 3+ sigma 15m bar, trade AGAINST it (minus = the move goes on); net of each coin's cost")
z, vb = (r / sd).to_numpy(), Fs["volume burst"].to_numpy()
ev = []
for h in name:
    for nm, m in (("up spike, short", z > 3), ("down spike, long", z < -3), ("up, volume 5x", (z > 3) & (vb > 5)), ("down, volume 5x", (z < -3) & (vb > 5))):
        i, j = np.nonzero(m & U & np.isfinite(Y[h]))
        g = Y[h][i, j] * (-1 if nm.startswith("up") else 1)
        d = pd.Series(g).groupby(idx[i].floor("D")).mean()
        ev.append((name[h], nm, len(g), g.mean() * 100, d.mean() / d.std() * len(d) ** .5, (g - cost[j]).mean() * 100, (-g - cost[j]).mean() * 100, (g - cost[j] > 0).mean() * 100))
e = pd.DataFrame(ev, columns="hold event n gross t_days net_against net_with win".split())
e.to_csv(HERE / "events15.csv", index=False)
for q in e.itertuples():
    print(f"  {q.hold:4} {q.event:17} n{q.n:6} gross {q.gross:+.3f}% t{q.t_days:+5.1f} | net against {q.net_against:+.3f}% with {q.net_with:+.3f}% win {q.win:.0f}%")
