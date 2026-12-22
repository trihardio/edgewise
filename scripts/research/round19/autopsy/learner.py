"""Let a model learn from 580k virtual copies of the bot's own trades which plans to take. Walk-forward by year; a label is used only once its trade had closed."""
from dipbook import *
import sys, warnings; warnings.filterwarnings("ignore")
sys.path.append(str(H.parent / "ml_crypto/data/pylib"))
from sklearn.ensemble import HistGradientBoostingRegressor as G
kind = sys.argv[1]
if kind == "swing": f = d.copy()
else:
    from plans import load; f = load("intraday_k24"); f = f[f.perp].copy(); f["L_hold_fp"] = f.L; f["L_hold_dist"] = (f.L - f.stop).abs()
day = (f.t_dec // 86400).astype(int).to_numpy(); f["day"] = day
i = day - I0; J = {c: k for k, c in enumerate(px.columns)}; j = np.array([J.get(c, -1) for c in f.coin]); ok = (i > 35) & (i < ND) & (j >= 0); f, i, j = f[ok], i[ok], j[ok]
def pan(n):
    x = pd.read_parquet(P / f"{n}.parquet"); x = x[[c for c in x if c.startswith("binance:")]]; x.columns = [c[8:] for c in x]; return x.reindex(columns=px.columns)
fund, tak = pan("fund"), pan("taker"); qv = pan("qv"); fund.index = tak.index = qv.index = px.index
lc = np.log(px); s = np.where(f.side == "long", 1, -1)
X = pd.DataFrame(index=f.index); X["side"] = s; X["lev"] = f.level.map({"fair value gap": 0, "order block": 1, "support": 2, "resistance": 2}); X["stop"] = ((f.L - f.stop).abs() / f.L).astype(float); X["pull"] = ((f.close - f.L).abs() / f.atr).astype(float); X["atr"] = f.atr / f.close
X["hour"] = f.t_dec // 3600 % 24
at = lambda M: M.shift(1).to_numpy()[i, j]                      # everything known at the plan day's 00:00 UTC
for k in (1, 3, 7, 30): X[f"c{k}"] = s * at(lc - lc.shift(k)); X[f"m{k}"] = s * (logi - logi.shift(k)).shift(1).to_numpy()[i]
b = np.log(px["BTCUSDT"]); 
for k in (1, 7, 30): X[f"b{k}"] = s * (b - b.shift(k)).shift(1).to_numpy()[i]
X["mv"] = idx.rolling(14).std().shift(1).to_numpy()[i]; X["fund"] = s * at(fund.rolling(3, min_periods=1).mean()); X["liq"] = liq.to_numpy()[i, j]
tb = (tak / qv) if (tak.max().max() > 5) else tak; X["tak"] = s * (at(tb.rolling(3, min_periods=1).mean()) - .5); X["volr"] = at(qv.rolling(3).mean() / qv.rolling(30, min_periods=10).mean())
y = f.L_hold_r.where(f.L_hold_filled).astype(float); yr = pd.to_datetime(f.day * 86400, unit="s").dt.year.to_numpy(); X = X.astype("float32")
P0 = pd.Series(np.nan, f.index)
for Y in range(2021, 2027):
    cut = pd.Timestamp(f"{Y}-01-01").timestamp(); tr = y.notna() & (f.L_hold_exit_ts < cut); te = yr == Y
    P0[te] = np.mean([G(max_iter=150, learning_rate=.04, max_leaf_nodes=16, min_samples_leaf=400 if kind == "swing" else 2000, l2_regularization=10, random_state=q).fit(X[tr], y[tr].clip(-1.5, 3.5)).predict(X[te]) for q in range(3)], 0)
f["pred"] = P0; o = f[P0.notna() & y.notna()].assign(y=y, yr=pd.Series(yr, f.index))
print(kind, len(o), "IC", round(o.pred.corr(o.y, method="spearman"), 3), {Y: round(x.pred.corr(x.y, method="spearman"), 3) for Y, x in o.groupby("yr")})
for q0 in (0, .5, .8, .9, .95, .98):
    # threshold from last year's predictions, not this year's
    parts = []
    for Y in range(2022, 2027): parts.append(o[(o.yr == Y) & (o.pred >= o.pred[o.yr == Y - 1].quantile(q0))])
    z = pd.concat(parts); g = z.groupby(z.day // 14).y.agg(["sum", "size"]); m = z.y.mean(); t = m / (((g["sum"] - m * g["size"]) ** 2).sum() ** .5 / len(z))
    print(f"top {1 - q0:.0%}: n {len(z)} R {m:+.3f} t {t:.1f} long share {(z.side == 'long').mean():.2f} by year {z.groupby('yr').y.mean().round(2).to_dict()} n {z.groupby('yr').size().tolist()}")
f[["coin", "side", "t_dec", "pred"]].to_parquet(H / f"data/pred_{kind}.parquet")
