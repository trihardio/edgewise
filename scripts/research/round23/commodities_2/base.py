"""Shared pieces of this lab: round 22's panels read-only, Sina's main-contract history from 2005, the China-minus-West score."""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; RS = H.parents[1]; PC = RS / "round22/picks_commodities"; sys.path.insert(0, str(PC))
from lib import C, ANN, sr, stat, yearly, vol, size, run, live, costs, NAME          # noqa: round 22's simulator
import china as Z
from funds import funds
OLD11 = dict(CU="COPPER", AU="GOLD", AG="SILVER", SC="CRUDE_W", FU="HEATOIL", SR="SUGAR11", CF="COTTON2", M="SOYMEAL", Y="SOYOIL", A="SOYBEAN", C="CORN")
METALS = dict(AL="ALUM.L", ZN="ZINC.L", NI="NICK.L", PB="LEED.L", SN="TINM.L")
def west():
    """West: weights, daily returns over cash and costs as round 22 left them (real contracts to March 2024, real funds after)."""
    w, B, r, cost = pd.read_pickle(PC / "data/west3.pkl"); return w, r, cost
def cn_cont(p):
    """Main contract day by day; on a day the contract changes only the session's own move counts, because the overnight step holds the gap between two contracts."""
    x = pd.read_parquet(H / f"data/cn0/{p}.parquet"); x = x[(x.c > 0) & (x.o > 0)]; raw = x.c.pct_change(); ses = x.c / x.o - 1; night = (x.o / x.c.shift(1) - 1).abs()
    oi = np.log(x.p.replace(0, np.nan)).diff().abs(); odd = oi > np.maximum(.12, 4 * oi.rolling(60, min_periods=20).median().shift(1)); far = night > 2 * night.rolling(60, min_periods=20).median().shift(1)
    return raw, raw.where(~(odd & far), ses).where(raw.abs() < .2), odd & far
def cn_all(ix=None):
    """Chinese daily returns: repaired main contract until the single contracts start (2019), then the single contracts."""
    z = Z.cn_panel()["r"]; o = {}
    for f in sorted((H / "data/cn0").glob("*.parquet")):
        p = f.stem; c = cn_cont(p)[1]; q = z[p].dropna() if p in z else pd.Series(dtype=float, index=pd.DatetimeIndex([])); q = q[q.index >= "2019-01-01"]
        o[p] = pd.concat([c[c.index < q.index[0]], q]) if len(q) else c
    x = pd.DataFrame(o)
    if ix is None: return x
    e = (1 + x.fillna(0)).cumprod().where(x.notna()).ffill(); on = x.notna().rolling(15, min_periods=1).max() > 0          # through levels, so a move on a day the West was closed is not lost
    u = ix.union(x.index); e, on = e.reindex(u).ffill(), on.astype(float).reindex(u).ffill(); return e.reindex(ix).pct_change(fill_method=None).where(on.reindex(ix) > 0)
def usdcny():
    x = pd.read_parquet(RS / "round20/macro_new/data/bis_xru.parquet")["CN"].dropna(); return x
