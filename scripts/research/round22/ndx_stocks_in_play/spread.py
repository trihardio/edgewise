"""Effective spread by time of day from 1-minute bars (Abdi and Ranaldo 2017: 4 E[(c - m_t)(c - m_t+1)], m = middle of the bar's log high and low), pooled over stock-days; ticks of LSE carry no quotes. -> data/spread.csv"""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; z = np.load(D / "grid.npz"); e = pd.read_parquet(D / "grid_ev.parquet"); real = z["real"]
h, l, c = [np.where(real, np.log(z[k].astype("float64")), np.nan) for k in "hlc"]; m = (h + l) / 2; X = 4 * (c[:, :-1] - m[:, :-1]) * (c[:, :-1] - m[:, 1:]); X[~(real[:, :-1] & real[:, 1:])] = np.nan
W = {"09:30": (10, 11), "09:31": (11, 12), "09:32-34": (12, 15), "09:35-39": (15, 20), "09:40-59": (20, 40), "10:00-29": (40, 70), "10:30-11:59": (70, 160), "12:00-14:59": (160, 340), "15:00-15:49": (340, 390), "15:50-58": (390, 398)}
S = e.tag.str.contains; G = {"S": S("S"), "S $100-300m": S("S") & (e.adv < 3e8), "S $300m+": S("S") & (e.adv >= 3e8), "S from 2022": S("S") & (e.d.dt.year >= 2022), "H": S("H"), "P": S("P")}; o = {}
for g, q in G.items():
    x = X[q.values]; o[g] = {}
    for w, (a, b) in W.items():
        v = np.nanmean(x[:, a:b], 1); v = v[np.isfinite(v)]; v = np.clip(v, np.quantile(v, .005), np.quantile(v, .995)); o[g][w] = round(1e4 * np.sqrt(max(v.mean(), 0)), 1)  # full spread, bps
t = pd.DataFrame(o); t.to_csv(D / "spread.csv"); print(t.to_string())
rng = (h - l); print("median 1-min range bps:", {w: round(1e4 * np.nanmedian(rng[S("S").values][:, a:b])) for w, (a, b) in W.items()})
