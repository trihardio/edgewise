"""Why funding differs between the raw archive and the 4h table; and is December's funding real?"""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; RS = ROOT / "scripts/research"
Z = np.load(H / "data/panel.npz"); days, C = pd.DatetimeIndex(Z["days"]), list(Z["coins"]); F, M = pd.DataFrame(Z["F"], days, C), pd.DataFrame(Z["M"], days, C)
a = pd.read_parquet(RS / "round19/trend/data/p4_fund.parquet"); a.index = a.index.tz_localize(None) if a.index.tz is None else a.index.tz_convert(None)
a = a.rename(columns=lambda c: c.replace("binance:", "")); a = a.loc[:, [c for c in C if c in a]]
print("p4 fund index", a.index[:2].tolist(), a.index[-1]); g = a.groupby((a.index - pd.Timedelta(hours=4)).floor("D")).sum().reindex(days).fillna(0)
d = (F[g.columns] - g)[days < "2026-10-31"]; bad = d.abs() > 2e-4
print("bad by year", bad.groupby(d.index.year).sum().sum(axis=1).to_dict(), "as member", int((bad & M[g.columns][days < "2026-10-31"]).sum().sum()))
top = bad.sum().nlargest(6); print(top.to_dict()); c = top.index[0]; t = d.index[bad[c]][:3]
raw = pd.concat([pd.read_parquet(p) for k in ("funding_archive", "funding") if (p := ROOT / f"data/cache/binance_vision/{k}/{c}.parquet").exists()]).sort_index(); raw.index = raw.index.tz_convert(None)
for u in t[:2]: print(c, u, "mine", F.loc[u, c], "table", g.loc[u, c]); print(raw[u:u + pd.Timedelta(days=1.3)].head(9).to_string()); print(a.loc[u:u + pd.Timedelta(days=1.2), c].to_string())
b = pd.read_parquet(RS / "round20/insider_crypto/data/dec_fund.parquet"); print("dec_fund", b.shape, b.index[:3].tolist(), b.index[-1], "median rows a coin", b.notna().sum().median())
w = F.where(M).abs(); print("Dec: largest mean abs funding a day, bp", (w["2026-12":].mean() * 1e4).nlargest(8).round(0).to_dict(), "median", round(float(w["2026-12":].stack().median() * 1e4), 2), "Nov median", round(float(w["2026-11"].stack().median() * 1e4), 2))
