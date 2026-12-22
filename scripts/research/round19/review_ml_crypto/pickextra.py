"""Leftovers: top-100 pickers put back in the choice, drawdown with December, biggest held coin-days against hourly bars, trade size."""
import runpy, contextlib, io
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path("picksim.py")
globals().update({k: v for k, v in G.items() if not k.startswith("__")})
SB = np.load("data/scores_big.npz"); W2, R2 = dict(W), dict(R)
for k in ("up30", "up100", "mean", "updn"):
    for N in (10, 30):
        for H in (7, 14, 28): c = ("big", k, N, H); W2[c] = lag(hedge(longs(SB[f"big_{k}"], N, H))); R2[c] = run(W2[c])
Q2 = pd.DataFrame(R2, index=days); z = Q2["big"].iloc[y0:E]; print("top-100 pickers alone, Sharpe min/med/max", (z.mean() / z.std() * 365 ** .5).quantile([0, .5, 1]).round(2).tolist())
Y2 = np.zeros_like(Y)
for y in range(2022, 2027):
    p = Q2["2021-07-20":f"{y-1}-12-30"]; pk = list((p.mean() / p.std()).nlargest(10).index); a = days.get_loc(pd.Timestamp(f"{y}-01-01", tz="UTC")); b = days.searchsorted(pd.Timestamp(f"{y+1}-01-01", tz="UTC")); print(y, "from top-100 pickers:", sum(k[0] == "big" for k in pk)); Y2[a:b] = sum(W2[k] for k in pk)[a:b] / 10
show("choice of 72 incl. top 100", Y2)
print("with December:", {n: stat(run(w)[y0:], days[y0:]) for n, w in (("chooser", Y), ("average", A))})
w = np.where(Y > 0, Y, 0)[y0:]; c = pd.DataFrame(w * np.nan_to_num(RET.to_numpy()[y0:]), days[y0:], coins).stack().nlargest(8)
R0 = "./scripts/research/round16/p2_data/binance/1h/"
for (d, s), v in c.items():
    try: h = pd.read_parquet(R0 + s + ".parquet").loc[d:d + pd.Timedelta(hours=24)]; print(d.date(), s, f"add {100*v:.2f}% weight {100*w[days[y0:].get_loc(d), coins.get_loc(s)]:.2f}% move {100*RET.at[d, s]:.0f}% day volume ${h.quote_volume.sum()/1e6:.0f}m hours traded {(h.quote_volume > 0).sum()} biggest hour {100*(h.close/h.open-1).max():.0f}%")
    except Exception as e: print(d.date(), s, "December bar", round(float(v), 4))
tr = np.abs(np.diff(Y, axis=0))[y0:]; ql = np.where(Y[1:] != 0, MQV.shift(1).to_numpy()[1:], np.nan)[y0:]
print("positions longs %.0f shorts %.0f; median 30d volume of longs $%.1fm; largest long %.1f%%"%((w > 1e-5).sum(1).mean(), (Y[y0:] < -1e-5).sum(1).mean(), np.nanmedian(np.where(w[1:] > 1e-5, ql, np.nan)) / 1e6, 100 * w.max()))
