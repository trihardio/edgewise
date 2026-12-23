"""IDX panel for the miner, 2003 to 2026-12-21: raw daily terminals known at the close. Source: round 19's checked arrays (ml_idx/data/px.npz: Yahoo survivors before 2020,
every listed stock after) and its volume (idx52w/data/panel.pkl). A stock that closed locked at its upper limit is out of the day's universe: tomorrow's open is not a real fill."""
import sys, warnings
from pathlib import Path
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R19 = ME.parents[1] / "round19"; D = ME / "data/idx"; D.mkdir(parents=True, exist_ok=True)
m = pd.read_pickle(R19 / "idx52w/data/panel.pkl"); val = (m["R"] * m["V"]).astype("float32"); cv = m["C"].columns; iv = m["C"].index; del m
z = np.load(R19 / "ml_idx/data/px.npz"); idx = pd.DatetimeIndex(z["idx"]); i0 = idx.searchsorted(pd.Timestamp("2003-01-01")); U = z["U"] & (z["v20"] >= 2e9); col = np.where(U[i0:].any(0))[0]
F = lambda a: pd.DataFrame(a[:, col].astype("float32"), idx)  # noqa: E731
C, O, H, L, R, tick, v20, ara, tr = (F(z[k]) for k in ("Cf", "O", "H", "L", "R", "tick", "v20", "ara", "tr")); U = U[:, col]; sec = z["sec"][col]; X = pd.Series(z["X"], idx)
val = val.reindex(index=idx, columns=z["cols"][col]).set_axis(range(len(col)), axis=1); C.columns = range(len(col)); trd = tr > 0
gap = pd.DataFrame(np.isnan(val.to_numpy()) & trd.to_numpy()).sum().sum(); print("traded days without a volume", gap)
sv = {}
def put(k, x): sv[k] = x.replace([np.inf, -np.inf], np.nan).to_numpy("float32")[i0:].T
r = np.log(C / C.shift(1)).clip(-.7, .7); u = pd.DataFrame(U, idx); mk = r.where(u).mean(axis=1)
hi, lo, op = H.where(trd), L.where(trd), O.where(trd & (O > 0))
put("r", r.where(trd)); put("rm", r.sub(mk, axis=0).where(trd)); S = pd.DataFrame(np.nan, idx, r.columns, dtype="float32")
for s in np.unique(sec):
    k = np.where(sec == s)[0]
    if s != "?" and len(k) > 4: S[k] = np.repeat(r[k].where(u[k]).mean(axis=1).to_numpy()[:, None], len(k), 1)
put("rs", (r - S).where(trd)); put("sec", S.where(trd)); put("lc", np.log(C)); put("lh", np.log(hi)); put("ll", np.log(lo)); put("hl", np.log(hi / lo)); put("clv", ((2 * C - hi - lo) / (hi - lo)).where(hi > lo, 0).where(trd))
put("up", np.log(hi / np.maximum(op, C))); put("dn", np.log(np.minimum(op, C) / lo)); put("gap", np.log(op / C.shift(1)).clip(-.5, .5)); put("oc", np.log(C / op).clip(-.5, .5))
lv = np.log(val.where(val > 0)); put("lqv", lv); put("am", np.log(r.abs().where(r.abs() > 0) / val.where(val > 0))); put("sg", np.sign(r).where(trd)); put("fl", (np.sign(r) * val / v20).clip(-20, 20).where(trd)); put("lim", ara.where(trd))
vo = r.rolling(60, min_periods=40).std(); xr = X.pct_change(); be = r.rolling(120, min_periods=80).cov(xr).div(xr.rolling(120, min_periods=80).var(), axis=0)
put("sz", np.log(v20)); put("ag", np.log(trd.cumsum().where(trd))); put("be", be); put("vo", vo); r252 = C / C.shift(252) - 1; v250 = r.rolling(250, min_periods=200).std()
put("Kmo", r252 / v250); put("Khi", C / C.rolling(250, min_periods=200).max()); put("Kvo", vo)      # what the Leaders and Neural books already trade
names = list(sv); np.save(D / "X.npy", np.stack([sv[k] for k in names])); T = len(idx) - i0
of = op.fillna(C.shift(1)); ret = (of.shift(-1) / of - 1).clip(-.6, 1.5); ret.iloc[-1] = (C.iloc[-1] / of.iloc[-1] - 1).clip(-.6, 1.5); print("open to open jumps over 60%", int((ret.where(u).abs() > .6).sum().sum()))
for k, x in dict(ret=ret, net=ret).items(): np.save(D / f"{k}.npy", x.fillna(0).to_numpy("float32")[i0:].T)
tk = tick.clip(0, .1).fillna(.02); np.save(D / "buy.npy", (tk + .0015).to_numpy("float32")[i0:].T); np.save(D / "sell.npy", (tk + .0025).to_numpy("float32")[i0:].T); np.save(D / "side.npy", np.full(len(col), .004, "float32"))
uu = U & ~(ara.to_numpy() > 0) & np.isfinite(vo.to_numpy()); np.save(D / "uni.npy", uu[i0:].astype("uint8").T); np.save(D / "rank.npy", v20.where(uu).rank(axis=1, ascending=False).to_numpy("float32")[i0:].T)
ma50 = C.rolling(50, min_periods=45).mean(); br = (C > ma50).where(u & ma50.notna()).mean(axis=1)
raw = {"breadth": br - .4, "x100": X / X.rolling(100).mean() - 1, "mk30": mk.rolling(30).sum(), "small": mk.rolling(30).sum() - np.log(X / X.shift(30))}
own = {"bvol": xr.rolling(30).std(), "disp": r.where(u).std(axis=1).rolling(10).mean(), "act": np.log(val.where(u).sum(axis=1).replace(0, np.nan)).rolling(10, min_periods=5).mean()}
raw |= {k: v - v.rolling(500, min_periods=250).median() for k, v in own.items()}; st = pd.DataFrame(raw).iloc[i0:]; np.save(D / "state.npy", np.where(st.isna(), np.nan, st > 0).astype("float32").T)
pd.Series(names).to_csv(D / "names.csv", index=False); pd.Series(z["cols"][col]).to_csv(D / "cols.csv", index=False); pd.Series(list(st)).to_csv(D / "states.csv", index=False); np.save(D / "idx.npy", idx[i0:].to_numpy("datetime64[D]")); np.save(D / "br.npy", br.to_numpy("float32")[i0:])
n = pd.Series(uu[i0:].sum(1), idx[i0:]).resample("YE").mean().round(); print("T", T, "N", len(col), "terminals", len(names), "members a day", {k.year % 100: int(v) for k, v in n.items()})
c = pd.DataFrame(tk.to_numpy()[i0:], idx[i0:]).where(pd.DataFrame(uu[i0:], idx[i0:])).median(axis=1).resample("YE").median(); print("median tick %", {k.year % 100: round(v * 100, 2) for k, v in c.items()})
