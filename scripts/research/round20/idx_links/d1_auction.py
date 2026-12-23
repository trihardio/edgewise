"""How far the close printed from the day's average price (value / volume), and what the next session gives back. All days against index-switch days."""
from ln import *
import glob
RES = ME.parents[1]; cols = ["date", "code", "prev", "high", "low", "close", "volume", "value", "fbuy", "fsell"]
x = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ME.parents[3] / "data/cache/brief/idx_official.parquet", columns=cols)]); x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x.drop_duplicates(["date", "code"], keep="last")
p = load("2020-01-02"); idx, pos = p["idx"], p["pos"]; x = x[x.code.isin(pos) & x.date.isin(idx)]; T, N = p["Cf"].shape; ii, jj = idx.get_indexer(x.date), x.code.map(pos).to_numpy()
def m(c): a = np.full((T, N), np.nan); a[ii, jj] = x[c]; return a
val, vol, cl, hi, lo = m("value"), m("volume"), m("close"), m("high"), m("low"); fn = m("fbuy") - m("fsell"); vw = np.where(vol > 0, val / np.where(vol > 0, vol, 1), np.nan); ds = cl / vw - 1; bad = (vw > hi * 1.001) | (vw < lo * .999); print("vwap outside the day's range", round(np.nanmean(bad[p["U"]]), 5)); ds[bad] = np.nan
np.savez_compressed(D / "flow.npz", ds=ds.astype("float32"), fn=(fn * vw).astype("float32"), val=val.astype("float32"))
msci = pd.read_csv(ME.parents[3] / "data/results/research/idx_round13/w3_events/msci_events.csv", parse_dates=["effective"]).effective.unique(); MS = np.isin(np.arange(T), [idx.searchsorted(d, "right") - 1 for d in msci if d >= idx[0]])
def third_fri(y, q): d = pd.Timestamp(y, q, 1); return d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)
FT = np.isin(np.arange(T), [idx.searchsorted(third_fri(y, q), "right") - 1 for y in range(2020, 2027) for q in (3, 6, 9, 12) if third_fri(y, q) <= idx[-1]])
qe = pd.Series(np.arange(T), idx).groupby(idx.to_period("M")).max(); LQ = np.isin(np.arange(T), [v for k, v in qe.items() if k.month in (1, 4, 7, 10)]); ME_ = np.isin(np.arange(T), qe.to_numpy()) & ~MS & ~LQ
C, O, tk = p["Cf"], p["O"], p["tick"]; liq = p["U"]; no = np.vstack([O[1:] / C[:-1] - 1, np.full((1, N), np.nan)]); nc = np.vstack([C[1:] / C[:-1] - 1, np.full((1, N), np.nan)]); n3 = np.vstack([C[3:] / C[:-3] - 1, np.full((3, N), np.nan)]); cost = .004 + 2 * tk; mk = np.nanmean(np.where(liq, nc, np.nan), 1)[:, None]
days = dict(all=np.ones(T, bool), msci=MS, ftse=FT, local=LQ, othermonthend=ME_, plain=~(MS | FT | LQ | ME_))
for lo_, hi_ in ((-1, -.05), (-.05, -.03), (-.03, -.02), (-.02, -.01), (.02, .03), (.03, .05), (.05, 1)):
    s = (ds > lo_) & (ds <= hi_) & liq; print(f"close vs average {100 * max(lo_, -.99):.0f}..{100 * min(hi_, .99):.0f}%")
    for k, d in days.items():
        q = s & d[:, None] & np.isfinite(no); 
        if q.sum() < 15: continue
        u = np.array([np.mean(nc[t, q[t]]) for t in np.where(q.any(1))[0]]); print(f"   {k:<14} n{q.sum():>6} d{q.any(1).sum():>5} open {100 * np.nanmean(no[q]):+.2f} close {100 * np.nanmean(nc[q]):+.2f} (day t {np.nanmean(u) / np.nanstd(u) * len(u) ** .5:+.1f}) exmkt {100 * np.nanmean((nc - mk)[q]):+.2f} 3d {100 * np.nanmean(n3[q]):+.2f} cost {100 * np.nanmean(cost[q]):.2f} net>0 {100 * np.nanmean((nc - cost)[q] > 0):.0f}%")
log("d1_auction", 42, "close against day average, next session, by kind of day")
