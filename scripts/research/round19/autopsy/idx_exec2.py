"""Same leaders book (idx52w), only the hour of the fill changes: next open, the signal day's own close (IDX post-closing session 16:05-16:15
trades at the closing price), or the next close. Stops keep the true open. Opens are real only from mid-2014, so read 2015 on."""
import sys, inspect; from pathlib import Path
H = Path(__file__).parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(H.parent / "idx52w"))
from final import *
import sim as SM
src = inspect.getsource(SM.sim)
stop_old = 'min(p["stop"], O[t, j]) if t > p["t"]'; assert src.count(stop_old) == 1
src = src.replace(stop_old, 'min(p["stop"], P["OS"][t, j]) if t > p["t"]').replace("def sim(", "def sim2(")
sell_old = 'close(j, t, O[t, j], sell.pop(j))'; assert src.count(sell_old) == 1
src = src.replace(sell_old, 'close(j, t, P["SX"][t, j], sell.pop(j))'); ns = dict(SM.__dict__); exec(src, ns); sim2 = ns["sim2"]
C, O = P["Cf"], P["O"]; pc = np.where(np.isfinite(O), np.vstack([C[:1], C[:-1]]), np.nan); nc = np.where(np.isfinite(O), C, np.nan)
def run(buy, sell, half_miss=0, **kw):
    Q = dict(P); Q["OS"] = O; Q["O"] = buy; Q["SX"] = sell
    if half_miss: Q["ara"] = P["ara"] | (np.random.default_rng(half_miss).random(O.shape) < .5)
    kw = dict(key=K, N=10, eq_w=True, wmax=.1, T=None, entry="open", gate=g, st=5., tm=3.) | kw
    return sim2(Q, F, s1, a, b, **kw)[0].pct_change().fillna(0)
if __name__ == "__main__":
    V = {"buy open, sell open (base)": (O, O), "buy same close, sell open": (pc, O), "buy open, sell same close": (O, pc), "both same close": (pc, pc), "buy next close, sell open": (nc, O), "buy same close, half of orders missed": (pc, O, 1)}
    out = {}
    for n, v in V.items():
        r = run(*v)["2015":]; out[n] = r; m = met(r); r2 = run(*v, k=2.)["2015":]
        print(f"{n:40s}", np.round(met(r), 2) if not isinstance(m, dict) else m, "| costs x2", np.round(met(r2), 2), list(years(r).values()))
    pd.DataFrame(out).to_parquet(H / "data/idx_exec.parquet")
