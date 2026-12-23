"""The calendar drops unit suffixes in 2026 for some events (92 instead of 92Bcf). Put each event's 2026 numbers back on its old scale."""
import numpy as np, pandas as pd, net
def fix(d):
    y = pd.to_datetime(d.date.astype(str)).dt.year; g = d[["reg", "name"]].apply(tuple, axis=1); suf = d.actual.astype(str).str.contains(r"[KMBT]", regex=True)
    old = d.a.abs().where((y < 2026) & suf).groupby(g).median(); new = d.a.abs().where((y == 2026) & ~suf).groupby(g).median(); r = np.log10(old / new); k = (np.round(r / 3) * 3).where(lambda x: x.abs() >= 3)
    m = 10.0 ** g.map(k).fillna(0); w = (y == 2026) & ~suf; print("rescaled events", int(k.notna().sum()), k.dropna().head(6).to_dict())
    for c in "acpf":
        s = ~d[{"a": "actual", "c": "consensus", "p": "previous", "f": "forecast"}[c]].astype(str).str.contains(r"[KMBT]", regex=True); d.loc[w & s, c] *= m[w & s]
    return d
