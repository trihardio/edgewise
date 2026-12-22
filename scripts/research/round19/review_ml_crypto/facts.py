"""My own fact set, written from the claim's wording before opening the lab's code. Saves float16 rank-free levels as a dict of frames."""
from panel import *
H, L, TK = rd("high"), rd("low"), rd("taker")
prem, fs = al(rd("prem", D)), al(rd("fsig"))
sqv, stk = al(rd("sqv")), al(rd("stk"))
r = C.pct_change(fill_method=None); lr = np.log(C).diff()
btc = r["BTCUSDT"]
def mu(x, n): return x.rolling(n, min_periods=max(1, n * 2 // 3)).mean()
def sd(x, n): return x.rolling(n, min_periods=max(2, n * 2 // 3)).std()
V30 = sd(r, 30).where(lambda x: x > 0.003)
f = {}
im = 2 * TK - 1
for n in (1, 3, 7, 14, 30): f[f"flow{n}"] = mu(im * QV, n) / mu(QV, n)
f["flow7_30"] = f["flow7"] - f["flow30"]
for n in (1, 3, 7, 14, 30): f[f"fund{n}"] = mu(fs, n)
f["fund7_30"] = f["fund7"] - f["fund30"]
for n in (1, 3, 7, 14, 30): f[f"prem{n}"] = mu(prem, n)
f["prem3_30"] = f["prem3"] - f["prem30"]
for n in (1, 3, 7, 14, 30, 60, 90, 180): f[f"ret{n}"] = C / C.shift(n) - 1
f["ret30s7"] = C.shift(7) / C.shift(30) - 1
for n in (7, 14, 60, 90): f[f"vol{n}"] = sd(r, n)
f["vol30"] = V30; f["volchg"] = f["vol7"] / V30
f["range14"] = mu(np.log(H / L), 14)
f["max30"] = r.rolling(30, min_periods=20).max(); f["min30"] = r.rolling(30, min_periods=20).min()
f["skew30"] = lr.rolling(30, min_periods=20).skew()
b = lr.rolling(60, min_periods=30).cov(lr["BTCUSDT"]).div(sd(lr["BTCUSDT"], 60) ** 2, axis=0)
f["beta60"] = b; f["idio30"] = sd(lr - b.mul(lr["BTCUSDT"], axis=0), 30)
f["dhigh30"] = C / H.rolling(30, min_periods=20).max(); f["dhigh90"] = C / H.rolling(90, min_periods=30).max()
f["dlow30"] = C / L.rolling(30, min_periods=20).min(); f["ath"] = C / H.cummax()
f["qv1"], f["qv7"], f["mqv"] = QV, mu(QV, 7), MQV
f["qv1_30"], f["qv7_30"], f["qv7_90"] = QV / mu(QV, 30), mu(QV, 7) / mu(QV, 30), mu(QV, 7) / mu(QV, 90)
f["amihud"] = mu(r.abs() / QV, 30); f["qvsd"] = sd(np.log(QV.where(QV > 0)), 30)
f["age"] = AGE.where(C.notna())
sim = 2 * stk - 1
for n in (3, 7, 14, 30): f[f"sflow{n}"] = mu(sim * sqv, n) / mu(sqv, n)
f["sshare7"] = mu(sqv, 7) / mu(QV, 7); f["sshare30"] = mu(sqv, 30) / mu(QV, 30); f["sshchg"] = f["sshare7"] / f["sshare30"]
f["sp_gap"] = f["sflow7"] - f["flow7"]
print(len(f), "facts")
names = list(f)
np.save(D + "names.npy", names)
X = np.stack([al(f[k]).replace([np.inf, -np.inf], np.nan).to_numpy("float32") for k in names]); np.save(D + "X.npy", X)
V30.astype("float32").to_parquet(D + "V30.parquet"); print(X.shape, np.isnan(X[:, OK.to_numpy()]).mean(1).round(2).tolist())
