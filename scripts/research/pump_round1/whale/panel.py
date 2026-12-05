"""Panel of every point-in-time perp coin's 1 h bars (< 2024-07-01) on a full hourly grid, for the fast simulator.

Columns: sym, time, o h l c v (NaN on a missing hour), atr14 (edgewise.ta.indicators.atr on the coin's own rows, as
the DSL's atr(14)), hh24 / ll24 (highest high / lowest low of the last 24 rows), fr (sum of real funding settlements
stamped inside the bar's hour, as a rate), fok (the coin has funding history at this bar), member (in the month's
perp_members_9999 list), liq (24 h traded value >= $1M). Event features come from events.features().
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import events as ev  # noqa: E402
import lib  # noqa: E402

from edgewise.ta.indicators import atr  # noqa: E402

PANEL = lib.OUT / "panel.parquet"


def build() -> pd.DataFrame:
    mem = lib.members(9999)
    coins = sorted(set().union(*mem.values()))
    parts = []
    for s in coins:
        d = lib.perp_1h(s)
        if d is None or len(d) < 300:
            continue
        f = ev.features(d)
        a = atr(d[["open", "high", "low", "close", "volume"]], 14)
        f["atr14"] = a.reindex(f.index)
        f["hh24"] = d["high"].rolling(24, min_periods=24).max().reindex(f.index)
        f["ll24"] = d["low"].rolling(24, min_periods=24).min().reindex(f.index)
        fr = lib.funding(s)
        if fr is not None and len(fr):
            per_bar = fr.groupby(fr.index.floor("1h")).sum()
            f["fr"] = per_bar.reindex(f.index).fillna(0.0)
            f["fok"] = f.index >= fr.index[0].floor("1h")
        else:
            f["fr"], f["fok"] = 0.0, False
        month = f.index.strftime("%Y-%m")
        f["member"] = [s in mem.get(m, ()) for m in month]
        f["liq"] = (f["value24"] >= 1e6).to_numpy()
        f["sym"] = s
        parts.append(f.rename_axis("time").reset_index())
    P = pd.concat(parts, ignore_index=True)
    assert P["time"].max() < lib.CUT
    P.to_parquet(PANEL)
    return P


class Panel:
    def __init__(self) -> None:
        if not PANEL.exists():
            build()
        cols = ["sym", "time", "o", "h", "l", "c", "atr14", "hh24", "ll24", "fr", "fok", "member", "liq"]
        df = pd.read_parquet(PANEL, columns=cols)
        assert df["time"].max() < lib.CUT
        self.n = len(df)
        code, syms = pd.factorize(df["sym"])
        self.code, self.syms = code.astype(np.int32), np.asarray(syms)
        tns = df["time"].dt.as_unit("ns").astype("int64").to_numpy()   # bar open, ns UTC
        self.tns = tns
        self.day = (tns // (86400 * 10**9)).astype(np.int32)
        m64 = tns.astype("datetime64[ns]")
        self.month = m64.astype("datetime64[M]").astype(np.int32)        # months since 1970-01 (an id, not a label)
        self.year = (m64.astype("datetime64[Y]").astype(np.int32) + 1970).astype(np.int16)
        for k in ("o", "h", "l", "c", "atr14", "hh24", "ll24", "fr"):
            setattr(self, k, df[k].to_numpy(float))
        self.fok = df["fok"].to_numpy(bool)
        self.member = df["member"].to_numpy(bool)
        self.liq = df["liq"].to_numpy(bool)
        del df
        last = np.r_[self.code[1:] != self.code[:-1], True]
        self.end = _ends(last)
        self.start = np.r_[0, np.flatnonzero(last)[:-1] + 1]               # first row of each coin code
        self.major = np.isin(self.syms[self.code], list(lib.MAJORS))
        self._code_of = {s: i for i, s in enumerate(self.syms)}

    @property
    def sym(self) -> np.ndarray:
        return _SymView(self)

    def index_of(self, sym: np.ndarray, t: pd.Series) -> np.ndarray:
        """Flat row of (sym, bar open time) pairs: the grid is a full hourly range per coin."""
        c = np.array([self._code_of[s] for s in sym])
        st = self.start[c]
        tn = pd.Series(t).dt.as_unit("ns").astype("int64").to_numpy()
        row = st + (tn - self.tns[st]) // (3600 * 10**9)
        assert (row <= self.end[st]).all() and (self.tns[row] == tn).all()
        return row

    def window(self, which: str) -> np.ndarray:
        if which == "train":
            return self.tns < lib.TRAIN_END.value
        if which == "val":
            return (self.tns >= lib.VAL_START.value) & (self.tns < lib.CUT.value)
        raise ValueError(which)

    def time(self, rows: np.ndarray) -> pd.DatetimeIndex:
        return pd.to_datetime(self.tns[rows], utc=True)


class _SymView:
    """P.sym[rows] -> symbol names without a 5M-row string array."""

    def __init__(self, P) -> None:
        self.P = P

    def __getitem__(self, rows):
        return self.P.syms[self.P.code[rows]]


def _ends(last: np.ndarray) -> np.ndarray:
    """For each row, the flat index of its coin's last row."""
    idx = np.where(last, np.arange(len(last)), len(last))
    return np.minimum.accumulate(idx[::-1])[::-1]


if __name__ == "__main__":
    P = build()
    print(len(P), P["sym"].nunique(), P[["o", "atr14", "fr"]].notna().mean().round(3).to_dict(), P["fok"].mean().round(3))
