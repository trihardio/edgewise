"""The 108 versions, spot then perp. Each: daily returns with BTC funding free and charged."""
import pickle, sys, time, itertools
import eng; from eng import *
part = sys.argv[1]; t0 = time.time()
D = load("data/raw.npz" if part == "perp" else "data/spot.npz")
if part == "spot":
    eng.T0 = pd.Timestamp("2017-07-01", tz="UTC"); D["b"] = 0; D["syms"] = [str(i) for i in range(D["O"].shape[1])]; D["F"] = np.full_like(D["O"], -.10 / 8760 if len(sys.argv) > 2 else 0)   # optional 10% a year borrow on the spot short
rsi, E = indicators(D["C4"]); rk = ranks(D["QV"], skip=D["b"]); out = {}
for lv, em, top in itertools.product((55, 60, 65, None), (100, 200, 300), (20, 40, 60)):
    s = signals(D["C4"], rsi, E[em], rk, lv or 0, top, lv is not None)
    for hold in (168, 336, 504):
        for bf in ((False, True) if part == "perp" else (False,)):
            r, t, g = run(D, s, hold=hold, btc_fund=bf); out[lv, em, top, hold, bf] = (r.astype("f4"), len(t))
    print(lv, em, top, round(time.time() - t0), flush=True)
pickle.dump(out, open(H / f"data/grid_{part}{"_borrow" * (len(sys.argv) > 2)}.pkl", "wb"))
