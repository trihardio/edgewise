"""Filing Drift with its IWM hedge moved into the day session only (short at the open auction, bought back at the closing auction), in the simulator of lab us_books_2 (read only).
Size = share of the account invested the evening before. Same picks, same days; only the hours of the hedge change."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "us_books_2"))
from us import *
import duckdb, fd; from hedge import hedge, full, weights, FEE
x = duckdb.sql(f"select d,o,c from '{O19}/yh.parquet' where sym='IWM' and d>='2009-06-01' order by d").df().drop_duplicates("d"); x["d"] = x.d.values.astype("datetime64[D]"); x = x.set_index("d").reindex(days); DAY = np.nan_to_num((x.c / x.o - 1).values); NIGHT = (1 + IWM) / (1 + DAY) - 1
def sess_hedge(r, iv, day=1., night=0., side=1e-4, fee=FEE):
    """short `day` x invested share from open to close, `night` x invested share from close to open. The part held in both sessions is not traded; borrow is due on the night part only."""
    h = np.r_[0, iv[:-1]]; return r - h * day * DAY - h * night * NIGHT - 2 * h * abs(day - night) * side - h * night * fee / 252
GRID = [(d, n) for d in (0., .5, 1., 1.5) for n in (0., .5, 1.)]
def rolling(r, iv, side=1e-4, grid=GRID, y0=2015):
    B = np.array([sess_hedge(r, iv, d, n, side) for d, n in grid]); o, C = r.copy(), {}
    for Y in range(2016, 2027): m = (yr >= y0) & (yr < Y); C[Y] = int(np.argmax(B[:, m].mean(1) / B[:, m].std(1))); o[yr == Y] = B[C[Y], yr == Y]
    return o, C, B
if __name__ == "__main__":
    L, _ = fd.load(); B = fd.book(L); own = np.nan_to_num(np.load(HERE.parent / "us_books_2/data/rel_age.npy"), nan=-1); rng = np.random.default_rng(5); m16 = yr >= 2016
    for lab, keep in (("paper", None), ("fresh", own < 3)):
        M, I = fd.grid(B, L, keep); r, v = full(M, I); hb, C0, _ = hedge(r, v); print(f"\n== {lab}: invested {v[m16].mean():.2f}"); show("no hedge", r); show("their hedge, January choice, real borrow", hb)
        a = sess_hedge(r, v, 1, 1); show("short all day and night, 100%", a)
        for d, n, s in ((1, 0, .5e-4), (1, 0, 1e-4), (1, 0, 2e-4), (1.5, 0, 1e-4), (1, .5, 1e-4), (0, 1, 1e-4)): h = sess_hedge(r, v, d, n, s); show(f"day {d} night {n}, {s*1e4:.1f}bp a side", h); print("      against theirs:", dl(h, hb))
        for s in (1e-4, 2e-4):
            o, C, _ = rolling(r, v, s); show(f"ROLLING day and night sizes, {s*1e4:.0f}bp", o); print("      against theirs:", dl(o, hb), {Y: GRID[c] for Y, c in C.items() if Y in (2016, 2019, 2022, 2026)})
        h = sess_hedge(r, v); dd = np.maximum.accumulate(np.cumprod(1 + h[m16])); print("fall", round(100 * (1 - np.cumprod(1 + h[m16]) / dd).max(), 1), "vol", round(h[m16].std() * 252 ** .5 * 100, 1), "theirs", round(hb[m16].std() * 252 ** .5 * 100, 1), "none", round(r[m16].std() * 252 ** .5 * 100, 1))
        z = []; iv = np.r_[0, v[:-1]]
        for _ in range(2000): u = rng.random(T) < .5; q = (r - iv * np.where(u, DAY, NIGHT) - 2 * iv * 1e-4)[m16]; z.append(q.mean() / q.std() * 252 ** .5)
        print("luck: short a random one of the two sessions each day, 2,000 runs: Sharpe mean", np.mean(z).round(2), "best", np.max(z).round(2), "| day session", (h[m16].mean() / h[m16].std() * 252 ** .5).round(2))
        np.savez(HERE / f"data/t19_{lab}.npz", r=r, v=v, hb=hb, h=h, o=rolling(r, v)[0])
