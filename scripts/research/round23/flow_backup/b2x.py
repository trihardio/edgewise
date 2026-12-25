"""Loss of a set of positions if every coin sat at its worst price of 10 October 2025 at once (round 22's crash.py, for this lab's coin lists)."""
from c import *
O = RS / "round17/data"; o, h, l = (pd.read_parquet(O / f"{k}.parquet") for k in ("open", "high", "low")); t = pd.Timestamp("2025-10-10", tz=o.index.tz); ky = {c.split(":")[-1]: c for c in o.columns if c.lower().startswith("binance")}
def crash(w, cols): s = pd.Series(w, cols); s = s[s.abs() > 1e-6]; s = s[[c in ky and np.isfinite(o.loc[t, ky[c]]) for c in s.index]]; k = [ky[c] for c in s.index]; up, dn = ((x.loc[t, k] / o.loc[t, k] - 1).to_numpy(float) for x in (h, l)); v = s.to_numpy(); return float(-(np.where(v > 0, v * dn, v * up)).sum())
