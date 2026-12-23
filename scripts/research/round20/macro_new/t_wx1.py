"""World growing regions: dry, hot and cold spells against the past years' own calendar window (ERA5, lagged six days). Signal at the close of day t, filled at the close of t+1."""
import numpy as np, pandas as pd, base as B, net
REG = dict(COFFEE=["cof_sulminas", "cof_cerrado", "cof_mogiana"], ROBUSTA=["cof_vietnam", "cof_espirito"], COCOA=["coc_soubre", "coc_daloa", "coc_ashanti", "coc_western"], SUGAR11=["sug_ribeirao", "sug_maharashtra", "sug_up", "sug_khonkaen"], SOYOIL=["palm_johor", "palm_sabah", "palm_riau", "palm_kalteng", "palm_sumut"],
           SOYBEAN=["soy_matogrosso", "soy_parana", "soy_pampas", "soy_rgs", "corn_iowa", "corn_illinois"], SOYMEAL=["soy_pampas", "soy_parana", "soy_rgs"], WHEAT=["whe_kansas", "whe_rostov", "whe_beauce", "whe_nsw", "whe_dakota", "whe_ukraine"], REDWHEAT=["whe_kansas"], CORN=["corn_iowa", "corn_illinois", "corn_nebraska", "corn_indiana", "corn_minnesota"], COTTON2=["cot_texas", "cot_gujarat"])
# growing months where water counts, by place
SE = dict(cof_sulminas=(9, 3), cof_cerrado=(9, 3), cof_mogiana=(9, 3), cof_vietnam=(4, 10), cof_espirito=(9, 3), coc=(1, 12), palm=(1, 12), sug_ribeirao=(10, 4), sug_maharashtra=(6, 10), sug_up=(6, 10), sug_khonkaen=(5, 10), soy=(11, 3), corn=(5, 8), whe_kansas=(3, 6), whe_rostov=(4, 6), whe_beauce=(3, 6), whe_nsw=(7, 10), whe_dakota=(5, 7), whe_ukraine=(4, 6), cot_texas=(5, 9), cot_gujarat=(6, 9))
w = pd.read_parquet(net.D / "weather.parquet"); print(w["loc"].nunique(), w.time.min(), w.time.max()); P = w.pivot(index="time", columns="loc", values="pr"); T = w.assign(m=(w.tx + w.tn) / 2).pivot(index="time", columns="loc", values="m"); N = w.pivot(index="time", columns="loc", values="tn")
def anom(s, w=10, mn=8):
    """z against the same calendar window of earlier years only (expanding)."""
    y = s.index.year.to_numpy(); k = np.minimum(s.index.dayofyear.to_numpy(), 365) - 1; yy = np.unique(y); A = np.full((len(yy), 365), np.nan); A[y - yy[0], k] = s.to_numpy(); m = np.full_like(A, np.nan); sd = m.copy(); E = np.concatenate([A[:, -w:], A, A[:, :w]], 1)
    for i in range(mn, len(yy)):
        q = np.lib.stride_tricks.sliding_window_view(E[:i], 2 * w + 1, axis=1); m[i] = np.nanmean(q, (0, 2)); sd[i] = np.nanstd(q, (0, 2))
    return pd.Series((s.to_numpy() - m[y - yy[0], k]) / np.maximum(sd[y - yy[0], k], 1e-6), s.index)
def inse(c, ix):
    a, z = SE.get(c) or SE[c.split("_")[0]]; mo = ix.month; return ((mo >= a) & (mo <= z)) if a <= z else ((mo >= a) | (mo <= z))
REG = {m: [c for c in v if c in P] for m, v in REG.items()}; REG = {m: v for m, v in REG.items() if v}; MK = list(REG); b = B.book(MK, "1998"); days = b.z.index
def known(s): x = s.copy(); x.index = x.index + pd.Timedelta(days=6); return x.reindex(days.union(x.index)).ffill(limit=5).reindex(days)
rows = []; keep = {}
def test(nm, sig, season):
    f = pd.DataFrame({m: pd.concat([(sig[c].where(inse(c, sig.index), 0) if season else sig[c]) for c in REG[m]], axis=1).mean(axis=1) for m in MK}); f = pd.DataFrame({m: known(f[m]) for m in MK}); f = (f * 1.3).clip(-2, 2).where(b.live)
    Y = B.single(b, f); y = Y.mean(axis=1); y = y[y.ne(0).idxmax():]; keep[nm] = f; B.log("crop_weather", nm, y); rows.append((nm, B.sr(B.single(b, f, gross=True).mean(axis=1)[y.index]), B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), *[round(B.sr(Y[m]), 1) for m in MK]))
for n in (15, 30, 60, 120):
    dry = pd.DataFrame({c: -anom(np.sqrt(P[c].rolling(n).sum())) for c in P}); 
    for s in (True, False): test(f"dry {n}d{' season' if s else ''}", dry, s)
    if n in (30, 60): test(f"dry {n}d change over 20d", dry - dry.shift(20), True)
for n in (10, 30):
    hot = pd.DataFrame({c: anom(T[c].rolling(n).mean()) for c in T})
    for s in (True, False): test(f"hot {n}d{' season' if s else ''}", hot, s)
print(pd.DataFrame(rows, columns=["signal", "gross", "net", "pre10", "10-17", "18-26"] + [m[:6] for m in MK]).round(2).to_string(index=False)); pd.concat(keep, axis=1).to_parquet(net.D / "f_wx.parquet")
