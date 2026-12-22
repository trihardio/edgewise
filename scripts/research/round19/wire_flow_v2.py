"""Flow Book v2 on paper against this lab's own code: python wire_flow_v2.py parity | fixture.

parity: src/edgewise/forwardtest/flow_v2.py, given only the 98 closed days it has live, against the lab's saved weights.
fixture: the lab's code on 60 real coins, saved for tests/test_flow_v2.py.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
os.chdir(HERE / "flowbook")
sys.path[:0] = [str(HERE / "flowbook"), str(ROOT / "src")]
sys.dont_write_bytecode = True
from core import *
from v2 import book_v2, trend

from edgewise.forwardtest import flow_v2 as f
from edgewise.forwardtest import trend_book as tb

DAYS = ("2022-06-15", "2023-03-10", "2024-08-05", "2025-10-10", "2026-05-20", "2026-10-30")
KEYS = {"oi": "oi_last", "oiv": "oiv_last", "ls": "ls_mean", "tta": "tta_mean"}
short = lambda d: d.set_axis([k.split(":")[1] for k in d], axis=1)


def inputs(P):
    return {k: short(v) for k, v in ({"close": P.c, "qv": P.qv, "taker": P.taker, "fund": P.fund} | {k: P.fact(v) for k, v in KEYS.items()}).items()}


def live(raw, i):
    """The module's grid, trend and scaled weights for day i, from the days it would have."""
    D = {k: v.iloc[i - 97:i + 1] for k, v in raw.items()}
    c, long = D["close"], raw["close"].iloc[i - 159:i + 1]
    rank, age = D["qv"].rolling(30, min_periods=15).median().rank(axis=1, ascending=False), c.notna().cumsum().where(c.notna())
    t = tb.weights(long, rank.reindex(long.index), age.reindex(long.index)).tail(f.WARM + 1)
    g = f.grid(D).tail(f.WARM + 1)
    return g.iloc[-1], t.iloc[-1], f.scaled(g + t, c).iloc[-1]


def parity():
    P = Panel(end=pd.Timestamp("2026-11-01", tz="UTC"))
    T, Q = (pd.read_parquet(f"data/T_{k}.parquet").reindex(P.idx).astype(float) for k in ("v2", "trend"))
    V = vol_target(P, T + Q)
    raw, (T, Q, V, A, net, ret) = inputs(P), map(short, (T, Q, V, band(P, V, .002), P.net, P.ret.fillna(0)))
    for day in DAYS:
        i = P.idx.get_loc(pd.Timestamp(day, tz="UTC"))
        g, t, s = live(raw, i)
        h = A.iloc[i - 1] * (1 + ret.iloc[i]) / (1 + (A.iloc[i - 1] * net.iloc[i]).sum())      # held through day i, drifted
        w, gap = f.band(s, h), lambda a, b: (a - b).abs()
        print(day, " ".join(f"{n} max {gap(a, b.iloc[i]).max():.1e} sum {gap(a, b.iloc[i]).sum():.1e} |" for n, a, b in
                            (("grid", g, T), ("trend", t, Q), ("scaled", s, V), ("after band", w, A))),
              f"gross {A.iloc[i].abs().sum():.3f} coins {(A.iloc[i].abs() > 1e-9).sum()} worst {gap(g, T.iloc[i]).idxmax()}", flush=True)


def fixture():
    P = Panel(end=pd.Timestamp("2026-10-21", tz="UTC"))
    n = P.fact("ls_mean").iloc[-130:].notna().sum()
    few = [k for k in P.cols if n[k] and P.rank[k].iloc[-1] <= 110][:60]
    few = sorted({*few[:58], "binance:BTCUSDT", "binance:ETHUSDT"})
    P.idx, P.cols = P.idx[-420:], few
    for k in ("o", "c", "qv", "taker", "fund", "fp"):
        setattr(P, k, getattr(P, k).reindex(index=P.idx, columns=few).astype(np.float32).astype(float))
    P.ret = (P.o.shift(-1) / P.o - 1).fillna(P.c / P.o - 1)
    P.net = P.ret.fillna(0) - P.fp
    P.med = P.qv.rolling(30, min_periods=15).median()
    P.age, P.vol = P.c.notna().cumsum().where(P.c.notna()), P.c.pct_change(fill_method=None).rolling(30, min_periods=20).std()
    P.rank = P.med.rank(axis=1, ascending=False)
    raw = inputs(P)
    # feats.facts() on this small panel, with its own formulas; only the facts the grid reads
    m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * .7))).mean()
    s = lambda x, n: x.rolling(n, min_periods=int(n * .8)).sum()
    sf, oi, oiv, ls, tta = (2 * P.taker - 1) * P.qv, *(P.fact(k) for k in KEYS.values())
    F = {f"tk{n}": m(P.taker, n) for n in (3, 7, 14, 28)} | {f"fu{n}": m(P.fund, n) for n in (1, 3, 7, 14)}
    F |= {"flow_oi7": s(sf, 7) / m(oiv, 7), "flow_oi28": s(sf, 28) / m(oiv, 28), "ls7": m(ls, 7), "ls_chg": ls / m(ls, 30),
          "oi7": oi / oi.shift(7), "oi30": oi / oi.shift(30), "tta7": m(tta, 7)}
    G = Sig.__new__(Sig)
    G.P, G.R, G.c = P, {k: v.to_numpy(np.float32) for k, v in F.items()}, {}
    T, Q = book_v2(P, G), trend(P)
    V = vol_target(P, T + Q)
    want = [short(x).iloc[-6:].to_numpy() for x in (T, Q, V, band(P, V, .002))]
    out = ROOT / "tests/fixtures/round19/flow_v2.npz"
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, coins=np.array(list(raw["close"])), last=str(P.idx[-1].date()), want=np.stack(want),
                        ret=P.ret.fillna(0).iloc[-6:].to_numpy(), net=P.net.iloc[-6:].to_numpy(),
                        close=raw["close"].iloc[-166:].to_numpy(np.float32),
                        **{k: v.iloc[-104:].to_numpy(np.float32) for k, v in raw.items() if k != "close"})
    print(out, out.stat().st_size, "gross", np.abs(want[3]).sum(1).round(3), "coins", (np.abs(want[3]) > 1e-9).sum(1))


if __name__ == "__main__":
    {"parity": parity, "fixture": fixture}[sys.argv[1]]()
