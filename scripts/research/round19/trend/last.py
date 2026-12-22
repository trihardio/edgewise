"""Causality test, random coins since 2022, the spread over single configs, and the picks file with 2027's rules."""
import os; os.environ["KIND"] = "spotx"
from rot_luck import *
import rot
pk = picks()["sharpe"]; W = bookr(pk); 
full = {i: w_rot(**cfg[i]) for i in pk["2023"][:6]}                         # same configs on data cut at 2023-06-30 must give the same weights
cut = pd.Timestamp("2023-06-30", tz="UTC"); T = int(M.idx.searchsorted(cut)); M0 = Mkt("spotx", end=cut); keep = (rot.M, rot.c, rot.lc, rot.vol); rot.M, rot.c = M0, M0.P["close"]; rot.lc = np.log(rot.c); rot.vol = rot.lc.diff().rolling(30, min_periods=20).std(); rot.MOM.clear()
print("largest weight difference on cut data:", max(float(np.abs(w_rot(**cfg[i]) - full[i][:T]).max()) for i in full)); rot.M, rot.c, rot.lc, rot.vol = keep; rot.MOM.clear()
Y = D[D.index.year >= 2020].to_numpy(float); cg = 100 * np.expm1(np.log1p(Y).sum(0) * 365 / len(Y)); sr = Y.mean(0) / Y.std(0) * 365**.5; Z = D[D.index.year >= 2022].to_numpy(float); c2 = 100 * np.expm1(np.log1p(Z).sum(0) * 365 / len(Z))
print("single configs 2020-26: cagr p10/50/90", np.percentile(cg, [10, 50, 90]).round(), "sharpe", np.percentile(sr, [10, 50, 90]).round(2), "| 2022-26 cagr", np.percentile(c2, [10, 50, 90]).round())
adj = np.array([g["gate"] != "none" and g["adj"] for g in cfg]); print("gated and volatility-ranked configs 2022-26", np.percentile(c2[adj], [10, 50, 90]).round())
p7 = rolling(D, 2027, 2027, k=20, how="sharpe")[1] if False else {2027: list(np.argsort(-crit(D.to_numpy(np.float64), "sharpe"), kind="stable")[:20])}
json.dump({"rule": "each year holds the equal average of these 20 weight sets", **{y: [{k: (str(v) if isinstance(v, str) else v) for k, v in cfg[int(i)].items()} for i in b] for y, b in {**pk, "2027": p7[2027]}.items()}}, open(HERE / "picks.json", "w"), default=lambda v: v.item(), indent=0)
print("2027:", pd.DataFrame([cfg[int(i)] for i in p7[2027]]).astype(str).agg(lambda s: s.value_counts().to_dict()).to_dict())
p22 = {y: b for y, b in pk.items() if int(y) >= 2022}; real = stat(exact(W)[0]["2022":]); rng = np.random.default_rng(11); mon = (M.idx.year * 12 + M.idx.month).to_numpy(); mon = mon - mon.min(); o_ = []
for j in range(60): s = stat(exact(bookr(p22, rng.random((mon.max() + 1, c.shape[1]))[mon].astype(np.float32)))[0]["2022":]); o_.append(float(s["cagr"]))
print("random coins since 2022: cagr mean", round(np.mean(o_), 1), "p95", round(np.percentile(o_, 95), 1), "max", round(max(o_), 1), "real", round(real["cagr"], 1), "share at or above", np.mean(np.array(o_) >= real["cagr"]))
