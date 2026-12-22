"""NASDAQ Harmonic PRZ Swing: exact DSL signals on every S&P 500 / 400 / Nasdaq-100 member of its day, then hedged forward return and the share of them that beat a random day of the same stock."""
from multiprocessing import Pool
from us_feat import *
ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT / "src"))
def init():
    global Z, spec, build; from edgewise.backtest import engine; from edgewise.strategies.spec import load_spec
    Z = setup(); spec = load_spec(ROOT / "strategies/nasdaq-harmonic-prz-swing.yaml"); build = engine.build_signals
def work(j):
    k = np.isfinite(Z["C"][:, j]) & np.isfinite(Z["O"][:, j]); 
    if k.sum() < 300 or not Z["U"][:, j].any(): return None
    df = pd.DataFrame({a: Z[b][k, j].astype(float) for a, b in (("open", "O"), ("high", "H"), ("low", "L"), ("close", "C"))} | {"volume": (Z["DV"] / Z["raw"])[k, j].astype(float)}, index=Z["dt"][k].tz_localize("UTC")); df.attrs["symbol"] = "NASDAQ:" + str(Z["sym"][j])
    m = build(spec, df)["long_entry"].to_numpy(bool); t = np.where(k)[0][m]; t = t[Z["U"][t, j]]; return np.column_stack([t, np.full(len(t), j)]) if len(t) else None
if __name__ == "__main__":
    n = len(load()["sym"])
    with Pool(2, init) as p: r = np.concatenate([x for x in p.imap_unordered(work, range(n), 16) if x is not None])
    np.save(D / "us_harm.npy", r); Z = setup(); F = feats(Z); C = pd.DataFrame(Z["C"]).ffill(limit=250).to_numpy("float32"); O = np.where(np.isfinite(Z["O"]), Z["O"], C); s = list(Z["sym"]).index("SPY"); y = Z["dt"].year.to_numpy()
    for u in ("ndx", "sp500", "sp400"):
        q = r[Z[u][r[:, 0], r[:, 1]]]
        for h in (10, 20, 40):
            w = q[q[:, 0] + h < len(C)]; t, j = w.T; x = C[t + h, j] / O[t + 1, j] - 1; a = x - np.clip(F["beta"][t, j], .3, 2.5) * (C[t + h, s] / O[t + 1, s] - 1); print(u, h, "n", len(w), f"net {100 * np.nanmean(x) - .1:.2f}% hedged {100 * np.nanmean(a) - .1:.2f}%", {int(b): round(float(100 * np.nanmean(a[(y[t] >= b) & (y[t] < b + 5)])), 2) for b in (2007, 2012, 2017, 2022) if ((y[t] >= b) & (y[t] < b + 5)).any()})
