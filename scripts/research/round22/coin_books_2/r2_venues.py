"""The same question on Gate, OKX and Bybit, by size of coin, and by up and down days."""
from sim import *
V = ROOT / "data/cache/round11_positioning/binance_daily"; F = {}; import re
for p in sorted(V.glob("*USDT.parquet")): x = pd.read_parquet(p, columns=["day", "oi_last", "oiv_last", "ls_last", "tta_last"]); x.index = pd.to_datetime(x.day); F[p.stem] = x
g = lambda k: pd.DataFrame({s: x[k] for s, x in F.items()}).sort_index().astype(float)["2022":]
ls, tta, oi, oiv = (g(k) for k in ("ls_last", "tta_last", "oi_last", "oiv_last")); px = np.log(oiv / oi).replace([np.inf, -np.inf], np.nan); r = px.diff(); r = r.where(r.abs() < 1.5)
R = oiv.rolling(30, min_periods=10).median().rank(axis=1, ascending=False); D = {"binance": ls}
st_ = lambda c: re.sub(r"^1(?:000)+", "", c[:-4])
G = {}
for c in ls:
    p = RR / f"round20/insider_crypto/data/gate/{st_(c)}.parquet"
    if p.exists(): x = pd.read_parquet(p, columns=["t", "lsr_account"]).drop_duplicates("t").set_index("t"); G[c] = pd.to_numeric(x.lsr_account, errors="coerce")
D["gate"] = pd.DataFrame(G).reindex(index=ls.index, columns=ls.columns)
for v in ("okx", "bybit"):
    q = sorted((ROOT / "data/cache/round11_positioning").glob(f"{v}*")) or sorted((RR / "round21/more_venues/data").glob(f"{v}*")); print(v, [str(i.name) for i in q][:3], [i.name for i in sorted(q[0].glob("*"))[:3]] if q else "")
dl = {k: np.log(v.where(v > 0)).diff() for k, v in D.items()}
def ic(a, b, k): a = a.where(k & b.notna()); return a.rank(axis=1).corrwith(b.where(a.notna()).rank(axis=1), axis=1)
T = {}
for v in dl:
    for nm, k in {"top 20": R <= 20, "21-100": (R > 20) & (R <= 100), "101+": R > 100}.items(): T[v, nm] = ic(dl[v], r, k)
both = dl["gate"].notna() & dl["binance"].notna(); T["same coins", "binance"] = ic(dl["binance"], r, both); T["same coins", "gate"] = ic(dl["gate"], r, both)
T["binance and gate", "change"] = ic(dl["binance"], dl["gate"], both)
print(pd.DataFrame(T).resample("QS").mean().round(2).to_string())
a, b = dl["binance"], r; rows = {}
for y, q in pd.Series(0, a.index).groupby(pd.PeriodIndex(a.index, freq="2Q")): i = q.index; A, B = a.loc[i].where(R.loc[i] > 20).to_numpy().ravel(), b.loc[i].to_numpy().ravel(); ok = np.isfinite(A) & np.isfinite(B); A, B = A[ok], B[ok]; rows[str(y)] = {f"{lo:+.0%}..{hi:+.0%}": np.median(A[(B > lo) & (B <= hi)]) for lo, hi in ((-1, -.1), (-.1, -.03), (-.03, 0), (0, .03), (.03, .1), (.1, .3), (.3, 2))} | {"sd": A.std(), "level": np.nanmedian(np.log(ls.loc[i].where(R.loc[i] > 20)))}
print("middle change of log ratio by the day's price move, coins outside the top 20"); print(pd.DataFrame(rows).T.round(3).to_string())
