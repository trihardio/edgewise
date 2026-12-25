"""Known the day before: 30-day median dollar volume, 30-day volatility, age, past worst day. Rows t use days up to t-1. And each coin's fall and rise inside every cascade window."""
from cas import *
q = np.stack([np.nansum(np.asarray(P15["qv"][t * 96:t * 96 + 96]), 0) for t in range(ND)]); c = np.stack([pd.DataFrame(np.asarray(P15["close"][t * 96:t * 96 + 96])).ffill().iloc[-1].to_numpy() for t in range(ND)])
live = np.isfinite(c) & (q > 0); q = pd.DataFrame(np.where(live, q, np.nan)); c = pd.DataFrame(np.where(live, c, np.nan)); r = c.ffill().pct_change(fill_method=None).where(live)
adv = q.rolling(30, min_periods=10).median().shift(1); vol = r.rolling(30, min_periods=10).std().shift(1); age = pd.DataFrame(live).cumsum().shift(1); run30 = (c.ffill() / c.ffill().shift(30) - 1).shift(1)
np.savez_compressed(D / "feat.npz", adv=adv.to_numpy(np.float32), vol=vol.to_numpy(np.float32), age=age.to_numpy(np.float32), run=run30.to_numpy(np.float32), c=c.to_numpy(np.float32))
x = pd.read_csv(H / "cascades.csv"); o = []
for d in x.window: t = DAYS.get_loc(pd.Timestamp(d)); z, lo, hi = window(t); ok = np.isfinite(z[0]); o.append(np.where(ok, lo.min(0), np.nan)); o.append(np.where(ok, hi.max(0), np.nan))
np.save(D / "falls.npy", np.stack(o).reshape(len(x), 2, K).astype(np.float32)); F = np.stack(o).reshape(len(x), 2, K)[:, 0]
from scipy.stats import spearmanr
rk = lambda v: pd.Series(v).rank(pct=True).to_numpy(); out = []
for i, d in enumerate(x.window):
    t = DAYS.get_loc(pd.Timestamp(d)); y = F[i]; ok = np.isfinite(y) & np.isfinite(vol.iloc[t]) & np.isfinite(adv.iloc[t]); g = lambda v: round(spearmanr(v[ok], y[ok])[0], 2); out.append((d, int(ok.sum()), round(float(np.median(y[ok])), 2), g(vol.iloc[t].to_numpy()), g(adv.iloc[t].to_numpy()), g(age.iloc[t].to_numpy()), g(run30.iloc[t].fillna(0).to_numpy())))
print(pd.DataFrame(out, columns=["d", "n", "med", "vol", "adv", "age", "run"]).to_string())
