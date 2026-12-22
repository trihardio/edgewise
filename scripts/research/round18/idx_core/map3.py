"""Blocking: R of new trades whose signal came within w sessions after an event, against all others. Design only."""
from lib18 import *
m, f, P = setup(); idx = P["idx"]; X = m["X"]; br = m["br50"]; xr = X.pct_change(); ec = pd.read_csv(W1 / "cache/ecb.csv", index_col=0, parse_dates=True).usdidr.shift(1).reindex(idx, method="ffill")
T = pd.read_parquet("cache/design_trades.parquet"); T = T.reset_index(drop=True); o = odd(T.d)
ret = m["ret"].to_numpy(float); v = np.nan_to_num(P["R"] * m["V"].to_numpy(float)); v20 = pd.DataFrame(v).rolling(20).mean().shift(1).to_numpy()
EV = {"br50<.50": br < .5, "br50<.40": br < .4, "br -.15 in 5d": br - br.shift(5) < -.15, "IHSG<ma50": X < X.rolling(50).mean(), "IHSG<ma20": X < X.rolling(20).mean(), "IHSG -3% day": xr < -.03, "IHSG -2% day": xr < -.02, "IHSG -5% 5d": X / X.shift(5) - 1 < -.05,
      "IHSG vol20 >1.5%": xr.rolling(20).std() > .015, "rupiah +1.5% 5d": ec / ec.shift(5) - 1 > .015, "rupiah +3% 20d": ec / ec.shift(20) - 1 > .03}
SV = {"stock +15% day in w": ret > .15, "stock -8% day in w": ret < -.08, "stock -5% & 3x value in w": (ret < -.05) & (v > 3 * v20)}
rows = []
def add(n, w, k):
    k = np.asarray(k); r = T.r.clip(upper=10); rows.append([n, w, k.sum()] + [r[k & h].mean() for h in (o, ~o)] + [r[~k & h].mean() for h in (o, ~o)] + [r[k & (T.rule == x)].mean() for x in ("v10", "alt", "calm")])
for n, e in EV.items():
    for w in (1, 5, 20): add(n, w, e.fillna(False).astype(float).rolling(w, min_periods=1).max().to_numpy()[T.s] > 0)
for n, e in SV.items():
    for w in (1, 5, 20, 60): add(n, w, pd.DataFrame(np.nan_to_num(e.astype(float))).rolling(w, min_periods=1).max().to_numpy()[T.s, T.j] > 0)
D = pd.DataFrame(rows, columns="event w n in_o in_e out_o out_e v10 alt calm".split()).round(2); D.to_csv("out/map3_block.csv", index=False); print(D.to_string(index=False))
