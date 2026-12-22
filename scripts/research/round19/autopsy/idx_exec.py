"""IDX: when in the day should a slow strategy buy and sell? Overnight against intraday drift, for all liquid stocks and for the leaders' signal names."""
import sys; from pathlib import Path
H = Path(__file__).parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(H.parent / "idx52w"))
from final import *
C, O, U = P["Cf"], P["O"], F["U"]; pc = np.vstack([C[:1], C[:-1]])
if __name__ == "__main__":
    ok = np.isfinite(O) & np.isfinite(C) & np.isfinite(pc) & (O > 0)
    on, dy = np.where(ok, O / pc - 1, np.nan), np.where(ok, C / O - 1, np.nan); on[abs(on) > .5] = np.nan; dy[abs(dy) > .5] = np.nan
    prevU = np.roll(U, 1, 0); sig = np.roll(s1, 1, 0) & ok       # signal on the close before
    for y in range(2011, 2027):
        m = idx.year == y; u = prevU[m]; s = sig[m]
        f = lambda x, z: 1e4 * np.nanmean(x[m][z]) if z.any() else np.nan
        print(y, "liquid: open==close %.2f, night %+.0f day %+.0f bps | leaders' signals n%d night %+.0f day %+.0f" % (np.nanmean((O[m] == C[m])[u & ok[m]]), f(on, u), f(dy, u), s.sum(), f(on, s), f(dy, s)))
