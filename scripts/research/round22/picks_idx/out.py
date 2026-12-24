"""Net results for every stock and session: buy at the next open, sell at the open 5, 10 or 20 sessions later. Fees 0.15% and 0.25%, one tick a side, price-limit locks, a halted holding waits,
   one that stops trading for good is sold at half its last price. data/f5.npy, f10.npy, f20.npy (stocks x days, by signal day), f*_2x.npy at double costs, buyp.npy, sell.npy."""
from base import *
sys.path.insert(0, str(RES / "round14/w1_idx_bear"))
import common as w1
DEAD = .5
def lt(p): return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25).astype("float64")
def main():
    A = {q: np.load(D / f"{q}.npy").astype("float32") for q in "OHLCR"}; days = pd.DatetimeIndex(np.load(D / "days.npy")); N, T = A["C"].shape; day = np.asarray((days - w1.DAY0).days)
    v20 = np.load(D / "v20.npy").T; liq = (v20 >= 1e9) & (np.nan_to_num(A["R"]) >= 60); np.save(D / "liq.npy", liq)
    cb = np.zeros((N, T), bool); cs = np.zeros((N, T), bool)
    for j in range(N):
        k = np.flatnonzero(np.isfinite(A["C"][j]))
        if len(k) < 5: continue
        r = (A["R"][j, k] / A["C"][j, k]).astype("float64"); oa, _, ld, fd, ob = w1.lock_flags(day[k], *(A[q][j, k] * r for q in "OHLC")); cb[j, k] = ~oa; cs[j, k] = ~(fd | (ob & ld))
    ro = A["O"] * A["R"] / A["C"]; tk = lt(np.nan_to_num(ro, nan=1.)) / ro
    last = pd.DataFrame(A["C"].T).ffill().to_numpy("float32").T; nx = np.full((N, T), T, "int32"); p = np.full(N, T, "int32")
    for i in range(T - 1, -1, -1): p = np.where(cs[:, i], i, p); nx[:, i] = p
    np.save(D / "canbuy.npy", cb); np.save(D / "nextsell.npy", nx)
    for tag, m in (("", 1.), ("_2x", 2.)):
        buy = (A["O"] * (1 + m * tk) * (1 + m * .0015)).astype("float32"); buy[~cb] = np.nan; sell = (A["O"] * (1 - m * tk) * (1 - m * .0025)).astype("float32")
        if not tag: np.save(D / "buyp.npy", buy); np.save(D / "sell.npy", sell)
        for h in (5, 10, 20):
            f = np.full((N, T), np.nan, "float32")
            for i in range(T - 1 - h):
                e = i + 1 + h; s = nx[:, e]; ok = s < T; px = np.where(ok, sell[np.arange(N), np.minimum(s, T - 1)], np.where(T - 1 - e >= 60, DEAD * last[:, e], np.nan)); f[:, i] = px / buy[:, i + 1] - 1
            np.save(D / f"f{h}{tag}.npy", f)
            if not tag:
                g = np.where(liq & np.isfinite(A["C"]), f, np.nan); y = days.year; s = pd.Series(np.nanmean(g, axis=0), index=days); print(h, "liquid stocks, mean net % by year", (100 * s.groupby(y).mean()).round(2).loc[2010:].to_dict(), "extreme", np.nanmax(g).round(1), "unfillable", round(float((liq[:, :-1] & ~cb[:, 1:]).sum() / liq.sum()), 4))
if __name__ == "__main__": main()
