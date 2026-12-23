"""How much of the return hangs on small choices inside the state? Each line changes one thing; option trades and picks stay the same."""
from stress import *
from state import panel, rank
c, q = panel("perp"); U = pickle.load(open(f, "rb"))["pre"]; dv = {k: dvol_rank(k) for k in ("BTC", "ETH")}; sp = pd.read_parquet(H / "data/state_spot.parquet").state
lab = {y: ("PS" if y == 2021 else "all", ">=.6", False) for y in range(2021, 2027)}
R = c.pct_change(fill_method=None); med = q.rolling(30, min_periods=15).median(); age = c.notna().cumsum()
def st2(top=80, minq=2e6, n1=30, nz=20, n3=90, w=730, nsd=30, use=(0, 1, 2), clip=None, skip=()):
    r = R.drop(columns=list(skip)) if skip else R; r = r.clip(-clip, clip) if clip else r; md = med[r.columns]; m = (md.rank(axis=1, ascending=False) <= top) & (md >= minq) & (age[r.columns] >= 30); x = r.where(m)
    z2 = (r / r.rolling(nsd, min_periods=20).std()).where(m).mean(axis=1) ** 2
    F = [x.mean(axis=1).rolling(n1).var() / x.rolling(n1, min_periods=min(20, n1)).var().mean(axis=1), z2.rolling(nz).mean(), z2.rolling(n3, min_periods=60).mean()]
    s = sum(rank(F[i], w) for i in use) / len(use); return pd.concat([sp[sp.index < "2020-10-01"], s[s.index >= "2020-10-01"]])
ls = pd.read_parquet(H.parent / "crypto_regime/data/state_all.parquet").p; ls.index = ls.index.tz_localize("UTC"); ls = ls.shift(-1, freq="D"); out = []
def go(nm, s):
    r, _ = chain(U, s, dv, picks=lab); a = stat(r); j = pd.concat([s, ls], axis=1).dropna()["2021":]; out.append((a["cagr"], a["sh"], a["dd"])); print(f"{nm:40} corr with lab state {j.corr().iloc[0,1]:.3f} days on {int((j.iloc[:,0] >= .6).sum()):4d} | yr {a['cagr']:.2f} sr {a['sh']:.2f} dd {a['dd']} | " + " ".join(f"{y%100}:{v:+.0f}" for y, v in a["yr"].items()), flush=True)
go("lab's own state file", ls); go("my state (members fixed at day t)", load_state()); go("rebuilt with the lab's daily membership", st2())
for k, a in {"top 40": dict(top=40), "top 60": dict(top=60), "top 120": dict(top=120), "top 200": dict(top=200), "no volume floor": dict(minq=0), "floor $10m": dict(minq=1e7), "corr 20d": dict(n1=20), "corr 45d": dict(n1=45), "z mean 10d": dict(nz=10), "z mean 30d": dict(nz=30), "slow 60d": dict(n3=60), "slow 120d": dict(n3=120), "rank 365d": dict(w=365), "rank 500d": dict(w=500), "rank 1000d": dict(w=1000), "deviation 60d": dict(nsd=60), "corr30 only": dict(use=(0,)), "corrz only": dict(use=(1,)), "corr90 only": dict(use=(2,)), "returns capped at 30%": dict(clip=.3), "without BTC and ETH": dict(skip=("BTCUSDT", "ETHUSDT"))}.items(): go(k, st2(**a))
o = np.array(out[2:]); print("22 variants: yearly", np.quantile(o[:, 0], [0, .25, .5, .75, 1]).round(2), "sharpe", np.quantile(o[:, 1], [0, .25, .5, .75, 1]).round(2), "dd", np.quantile(o[:, 2], [0, .5, 1]))
s = st2()
for t in (.4, .45, .5, .55, .6, .65, .7, .75, .8):
    b = {k: ((np.minimum(s.shift(1).reindex(DAYS).fillna(0), dv[k].reindex(DAYS).fillna(0))) >= t).values * 1. for k in dv}; show(f"both thresholds {t}, all three", curve(U, b)["2021":])
s.rename("state").to_frame().to_parquet(H / "data/state_labdef.parquet")
