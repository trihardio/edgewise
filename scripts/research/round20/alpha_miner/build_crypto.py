"""Crypto panel for the miner: raw daily terminals, one float32 row per coin (coin x day), all known at the day's 24:00 UTC.
Source: round 19's Binance perp panel (dead coins kept) plus its December 1-21 download. Days after 2026-11-30 are saved but the search never reads them."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ME = Path(__file__).resolve().parent
sys.path.insert(0, str(ME.parents[1] / "round19/ml_crypto"))
import numpy as np, pandas as pd  # noqa: E402
import dec  # noqa: E402  (round 19, read only)
from dec import PX, X  # noqa: E402
D = ME / "data/crypto"; D.mkdir(parents=True, exist_ok=True)
P = PX(); idx, cols = P.idx, P.cols
ever = (P.rank <= 150).any() & ((P.med >= 2e6) & (P.age >= 30)).any(); C = [c for c in cols if ever[c]]
u = P.uni(150)[C]; sv = {}
def put(k, x): sv[k] = x[C].replace([np.inf, -np.inf], np.nan).to_numpy(np.float32).T
c, o, h, l = P.c, P.o, P.h, P.l; r = np.log(c).diff().clip(-1.5, 1.5); mk = r.where(P.uni(150)).mean(axis=1); btc = r["binance:BTCUSDT"]
beta = (r.rolling(60, min_periods=30).cov(btc).div(btc.rolling(60, min_periods=30).var(), axis=0)).shift(1)
put("r", r); put("rm", r.sub(mk, axis=0)); put("rb", r - beta.mul(btc, axis=0)); put("lc", np.log(c)); put("hl", np.log(h / l)); put("clv", ((2 * c - h - l) / (h - l)).where(h > l, 0).where(c.notna()))
put("up", np.log(h / np.maximum(o, c))); put("dn", np.log(np.minimum(o, c) / l)); put("lh", np.log(h)); put("ll", np.log(l)); put("lqv", np.log(P.qv.where(P.qv > 0))); put("tk", P.taker - .5)
f = {k: P.fact(k) for k in ("sf_us", "qv_us", "sf_asia", "qv_asia", "sf_up", "qv_up", "sf_dn", "qv_dn", "nbuy", "s_us", "s_asia", "r2", "r3", "r2dn", "absr", "rsf", "sf2", "prem", "oi_last", "oiv_last", "ls_mean", "tta_mean", "ttp_mean", "qv")}
for a in ("us", "asia", "up", "dn"): put(f"tk{a}", f[f"sf_{a}"] / f[f"qv_{a}"].where(lambda v: v > 0))
put("nbuy", f["nbuy"]); put("rus", f["s_us"]); put("ras", f["s_asia"]); put("rv", np.sqrt(f["r2"])); put("sk", f["r3"] / f["r2"].where(lambda v: v > 0) ** 1.5); put("dv", f["r2dn"] / f["r2"].where(lambda v: v > 0))
put("am", np.log(f["absr"].where(lambda v: v > 0) / f["qv"].where(lambda v: v > 0))); put("fc", f["rsf"] / np.sqrt(f["r2"] * f["sf2"]).where(lambda v: v > 0)); put("eff", r.abs() / f["absr"].where(lambda v: v > 0))
put("fu", P.fund); put("pr", f["prem"]); put("doi", np.log(f["oi_last"].where(lambda v: v > 0)).diff().clip(-1.5, 1.5)); put("oiq", np.log(f["oiv_last"].where(lambda v: v > 0) / P.med)); put("ls", np.log(f["ls_mean"].where(lambda v: v > 0)))
put("tta", np.log(f["tta_mean"].where(lambda v: v > 0))); put("ttp", np.log(f["ttp_mean"].where(lambda v: v > 0)))
S = X.spot("full", idx, pd.Index(cols)); put("st", (S["tbq"] / S["qv"].where(lambda v: v > 0)).astype(float) - .5); put("sq", np.log(S["qv"].where(lambda v: v > 0).astype(float) / P.qv.where(P.qv > 0)))
b = c / S["close"].astype(float); put("bs", b.where((b - 1).abs() < .2)); put("sz", np.log(P.med)); put("ag", np.log(P.age)); put("be", beta); put("vo", P.vol)
put("Ktk", P.taker.rolling(7, min_periods=5).mean()); put("Kfu", P.fund.rolling(3, min_periods=2).mean()); put("Kpr", f["prem"].rolling(7, min_periods=5).mean())   # what the Flow Book already trades: only for the NEUK step
names = list(sv); np.save(D / "X.npy", np.stack([sv[k] for k in names]))
put("ret", P.ret.fillna(0)); put("net", P.net.fillna(0)); put("fp", P.fp.fillna(0)); put("med", P.med); put("rank", P.rank)
for k in ("ret", "net", "fp", "med", "rank"): np.save(D / f"{k}.npy", sv[k])
np.save(D / "uni.npy", u.to_numpy(np.uint8).T); np.save(D / "side.npy", P.side[[list(cols).index(k) for k in C]].astype(np.float32))
# market states: 1 / 0 / nan, each against its own past
ma50 = c.rolling(50, min_periods=30).mean(); br = (c > ma50).where(P.uni(150) & ma50.notna()).mean(axis=1); bc = c["binance:BTCUSDT"]
raw = {"breadth": br - .5, "btc100": bc / bc.rolling(100, min_periods=50).mean() - 1, "mk30": mk.rolling(30, min_periods=20).sum(), "alts": mk.rolling(30, min_periods=20).sum() - btc.rolling(30, min_periods=20).sum()}
own = {"bvol": btc.rolling(30, min_periods=20).std(), "fund": P.fund.where(P.uni(150)).mean(axis=1).rolling(7, min_periods=5).mean(), "disp": r.where(P.uni(150)).std(axis=1).rolling(10, min_periods=7).mean(), "flow": P.taker.where(P.uni(150)).mean(axis=1).rolling(7, min_periods=5).mean(), "act": np.log(P.qv.where(P.uni(150)).sum(axis=1)).rolling(7, min_periods=5).mean()}
raw |= {k: v - v.rolling(365, min_periods=120).median() for k, v in own.items()}
st = pd.DataFrame(raw); np.save(D / "state.npy", np.where(st.isna(), np.nan, st > 0).astype(np.float32).T)
pd.Series(names).to_csv(D / "names.csv", index=False); pd.Series(C).to_csv(D / "cols.csv", index=False); pd.Series(list(st)).to_csv(D / "states.csv", index=False); np.save(D / "idx.npy", idx.tz_localize(None).to_numpy("datetime64[D]"))
print("T", len(idx), "N", len(C), "terminals", len(names)); z = np.stack([sv[k] for k in names]); ok = u.to_numpy().T; y = idx.year
print(pd.DataFrame({k: [round(float(np.isnan(z[i][:, y == Y][ok[:, y == Y]]).mean() * 100)) for Y in (2020, 2021, 2023, 2025, 2026)] for i, k in enumerate(names)}).T.pipe(lambda d: d[d.max(axis=1) > 3]).to_string(header=False))
z = z[:, :, -21:][:, ok[:, -21:]]; print("missing in December", {k: round(float(np.isnan(z[i]).mean() * 100)) for i, k in enumerate(names) if np.isnan(z[i]).mean() > .05}); print("states on", st.gt(0).mean().round(2).to_dict())
