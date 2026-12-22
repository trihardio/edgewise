"""The ml_crypto lab's panel carried on past 2026-11-30, for refits. extend(end) keeps wiring_ml/data/ext.parquet: one row per coin and
closed day, first the lab's own December download, then Binance's public API for every later day (dead coins too, while it answers)."""
import os, sys
from pathlib import Path

WIRE = Path(__file__).resolve().parent
ROOT = WIRE.parents[3]
os.chdir(WIRE.parent / "ml_crypto")
sys.dont_write_bytecode = True
sys.path[:0] = [str(WIRE.parent / "ml_crypto"), str(ROOT / "src")]
from base import *  # noqa: E402,F403  (puts the lab's LightGBM and the flow book lab on the path)
import core  # noqa: E402,F401  (the flow book lab's, before facts.py puts round 16's file of that name on the path)
sys.path.insert(0, str(ROOT / "scripts/research/round18/sleeves"))
import facts as X  # noqa: E402
sys.path.insert(0, str(WIRE.parent / "ml_crypto"))                              # base.py put flowbook/ first, which has an opt.py too

from edgewise.forwardtest import flow_book as fb  # noqa: E402
from edgewise.forwardtest import ml_crypto as live  # noqa: E402

DATA, R18 = WIRE / "data", ROOT / "scripts/research/round18/sleeves"
DAY, LAB_END = pd.Timedelta(days=1), pd.Timestamp("2026-12-01", tz="UTC")
BARS, SPOT = ["o", "h", "l", "c", "qv", "taker"], ["close", "qv", "n", "tbq"]


def by_day(h, p, f, s, first, end):
    """One coin: hourly bars (open high low close qv tb), premium, funding stamps, daily spot. First hour of h may be the hour before."""
    d = live.day_sums(h[["close", "qv", "tb"]])
    g = h.groupby(h.index.floor("D"))
    d = d.assign(o=g.open.first(), h=g.high.max(), l=g.low.min(), c=g.close.last(), qv=g.qv.sum(), taker=g.tb.sum() / g.qv.sum())
    d = d.loc[first:].reindex(pd.date_range(first, end - DAY, freq="D"))
    d["prem"] = p.groupby(p.index.floor("D")).mean()
    d["fund"] = f.groupby(f.index.floor("D")).sum()
    d["fp"] = f.groupby((f.index - pd.Timedelta(minutes=1)).floor("D")).sum()     # a stamp at 00:00 belongs to the position before it
    return d.join(s.add_prefix("s_")) if s is not None else d


def seed():
    """The lab's download of December 1-21, 2026."""
    rd = lambda k: pd.read_parquet(f"data/dec_{k}.parquet")  # noqa: E731
    h, p, f, s = (dict(list(rd(k).groupby(level=0))) for k in "hpfs")
    flat = lambda d: d.droplevel(0)  # noqa: E731
    last, end, out = pd.read_parquet(R17 / "close.parquet").iloc[-1], pd.Timestamp("2026-12-22", tz="UTC"), {}
    for k in h:
        b = flat(h[k]); before = pd.DataFrame({c: [np.nan] for c in b}, [LAB_END - pd.Timedelta(hours=1)]); before["close"] = last["binance:" + k]
        out[k] = by_day(pd.concat([before, b]), flat(p[k]).p if k in p else pd.Series(dtype=float, index=b.index[:0]),
                        flat(f[k]).f if k in f else pd.Series(dtype=float, index=b.index[:0]), flat(s[k]) if k in s else None, LAB_END, end)
    return pd.concat(out, names=["sym", "day"]).reset_index()


def fetch(sym, a, end):
    """One coin from day a to end, in pages. None when Binance has no bars for it."""
    ms = lambda t: int(t.timestamp() * 1000)  # noqa: E731
    F, frames = live.Binance.base + "/fapi/v1/", {"klines": [], "premiumIndexKlines": []}
    for kind in frames:
        t = a - pd.Timedelta(hours=1)
        while t < end:
            n = min(1500, int((end - t) / pd.Timedelta(hours=1)))
            frames[kind].append(live._hours(sym, kind, t, t + n * pd.Timedelta(hours=1))); t += n * pd.Timedelta(hours=1)
    h, p = (pd.concat(x) for x in frames.values())
    if h.empty:
        return None
    h = h[[1, 2, 3, 4, 7, 10]].set_axis(["open", "high", "low", "close", "qv", "tb"], axis=1)
    rows, t = [], ms(a) - 30_000
    while t is not None:
        got = live._ask(F + "fundingRate", symbol=sym, startTime=t, endTime=ms(end) + 60_000, limit=1000)
        rows += got; t = got[-1]["fundingTime"] + 1 if len(got) == 1000 else None
    f = pd.Series([float(r["fundingRate"]) for r in rows], pd.DatetimeIndex(pd.to_datetime([r["fundingTime"] for r in rows], unit="ms", utc=True)).round("min"), dtype=float)
    s = None
    for name in dict.fromkeys((sym, sym.replace("1000000", "", 1), sym.replace("1000", "", 1))):
        try:
            got = live._get(live.SPOT + "/klines", symbol=name, interval="1d", startTime=ms(a), endTime=ms(end) - 1, limit=1000)
        except Exception as e:  # noqa: BLE001 - 400: no such spot pair
            if getattr(e, "code", 0) != 400: raise
            continue
        if got:
            s = pd.DataFrame([[float(r[i]) for i in (4, 7, 8, 10)] for r in got], pd.to_datetime([r[0] for r in got], unit="ms", utc=True), SPOT); break
    return by_day(h, p[4], f, s, a, end)


def extend(end):
    path = DATA / "ext.parquet"
    T = pd.read_parquet(path) if path.exists() else seed()
    lab = [c.split(":")[1] for c in Panel().cols]
    last = T.groupby("sym").day.max().to_dict()
    if min(last.values()) < end - DAY or max(last.values()) < end - DAY:
        todo = {s: last[s] + DAY if s in last else LAB_END for s in dict.fromkeys(lab + fb.coins())}
        todo = [s for s, a in todo.items() if a < end]; print("reading", len(todo), "coins to", end.date(), flush=True)
        for i in range(0, len(todo), 40):
            got = fb._many(lambda s: fetch(s, last[s] + DAY if s in last else LAB_END, end), todo[i:i + 40])
            if got:
                T = pd.concat([T, pd.concat(got, names=["sym", "day"]).reset_index()], ignore_index=True); T.to_parquet(path)
    T.to_parquet(path)
    return T[T.day < end]


class Ext(Panel):
    """The lab's Panel with the extension's days and coins; same derived numbers."""
    def __init__(self, end):
        super().__init__()
        T = extend(end); T["key"] = "binance:" + T.sym
        self.days = pd.date_range(LAB_END, end - DAY, freq="D")
        self.cols = [*self.cols, *sorted(set(T.key[T.c.notna()]) - set(self.cols))]
        self.new = {k: T.pivot(index="day", columns="key", values=k).reindex(index=self.days, columns=self.cols) for k in T if k not in ("sym", "day", "key")}
        for k in (*BARS, "fund", "fp"):
            setattr(self, k, self.join(getattr(self, k), self.new[k]))
        self.fp = self.fp.fillna(0); self.idx = self.c.index
        self.ret = (self.o.shift(-1) / self.o - 1).fillna(self.c / self.o - 1); self.net = self.ret.fillna(0) - self.fp
        self.med = self.qv.rolling(30, min_periods=15).median(); self.age = self.c.notna().cumsum().where(self.c.notna())
        self.vol = self.c.pct_change(fill_method=None).rolling(30, min_periods=20).std(); self.rank = self.med.rank(axis=1, ascending=False)
        self.side = np.array([5e-4 + (2e-4 if k.split(":")[1] in MAJ else 1e-3) for k in self.cols])
        old = X.spot
        X.spot = lambda mode, idx, cols: {k: self.join(v[v.index < LAB_END], self.new["s_" + k]).reindex(idx) for k, v in old(mode, idx, cols).items()}

    def join(self, a, b):
        return pd.concat([a.reindex(columns=self.cols), b])

    def fact(self, k):
        a = pd.read_parquet(R18 / f"cache/facts_full/{k}.parquet"); n = self.new.get("hqv" if k == "qv" else k)
        return (self.join(a[a.index < LAB_END], n) if n is not None else a).reindex(index=self.idx, columns=self.cols).astype(float)
