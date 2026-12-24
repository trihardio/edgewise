"""How often a tradable stock stops trading for 60 sessions or more (Rp 1 bn a day, price 60 or more on its last day), and what it was worth when it came back. Also: how many companies are still missing before 2020."""
import pathlib, re, numpy as np, pandas as pd
D = pathlib.Path("scripts/research/round22/idx_dead/data"); p = pd.read_pickle(D / "panel_repaired.pkl"); idx = p["C"].index; C, R, V = p["C"].to_numpy(), p["R"].to_numpy(), p["V"].to_numpy(); names = [c[4:] for c in p["C"].columns]; T = len(idx); tr = np.isfinite(C); val = np.nan_to_num(R * V); a0 = idx.searchsorted(pd.Timestamp("2011-01-01")); out = []
for j, c in enumerate(names):
    t = np.r_[np.flatnonzero(tr[:, j]), T]
    for i in np.flatnonzero(np.diff(t) > 60):
        a, b = t[i], t[i + 1]
        if a < a0 or val[max(a - 19, 0):a + 1, j].mean() < 1e9 or R[a, j] < 60: continue
        out.append((c, idx[a], idx[b] if b < T else pd.NaT, b - a, R[a, j], C[b, j] / C[a, j] - 1 if b < T else np.nan, C[min(b + 20, T - 1), j] / C[a, j] - 1 if b < T else np.nan, C[a, j] / np.nanmax(C[max(a - 250, 0):a + 1, j]) - 1))
s = pd.DataFrame(out, columns="code stop back sessions price first after20 below_high".split()); s.to_csv(D.parent / "stops.csv", index=False, float_format="%.3f")
print("tradable stocks that stopped for 60+ sessions since 2011", len(s), "came back", int(s.back.notna().sum()), "not yet", int(s.back.isna().sum()), "| by year", s.stop.dt.year.value_counts().sort_index().to_dict())
print("came back at (mean, median, worst)", round(s["first"].mean(), 2), round(s["first"].median(), 2), round(s["first"].min(), 2), "| 20 sessions later", round(s.after20.mean(), 2), round(s.after20.median(), 2), "| distance from the one-year high on the last day, median", round(s.below_high.median(), 2), "within 10% of the high:", int((s.below_high > -.1).sum()))
print(s[s.below_high > -.1].assign(stop=lambda z: z.stop.dt.date, back=lambda z: z.back.dt.date).round(2).to_string(index=False))
q = pd.read_csv(D / "delisted_2009_2020.csv"); mo = dict(zip("jan feb mar apr mei may jun jul agt agu aug sep okt oct nov nop des dec".split(), (1, 2, 3, 4, 5, 5, 6, 7, 8, 8, 8, 9, 10, 10, 11, 11, 12, 12)))
def dt(x): m = re.match(r"(\d+)\D+([A-Za-z]{3})\w*\D+(\d{4})", str(x)); return pd.Timestamp(int(m[3]), mo[m[2].lower()], min(int(m[1]), 28)) if m and m[2].lower() in mo else pd.NaT
q["a"], q["b"] = q.listed.map(dt), q.delisted.map(dt); print("dates not read", int(q.a.isna().sum()), int(q.b.isna().sum())); n = pd.read_parquet(D / "need.parquet"); n = n[~n.kaggle & (n.index != "TRIO")]; y0 = {}
have = p["C"].notna().groupby(idx.year).any().sum(axis=1)
for y in range(2009, 2020): m = ((q.a.fillna(pd.Timestamp("2000-01-01")) <= f"{y}-12-31") & (q.b.fillna(pd.Timestamp(int(1e4) if False else 2020, 1, 1)) > f"{y}-01-01") & (q.year < 2020)).sum() + len(n) + 1; y0[y] = (int(have[y]), int(m), round(100 * m / (have[y] + m), 1))
print("year: names in the repaired table, still missing (at most), missing %", y0)
