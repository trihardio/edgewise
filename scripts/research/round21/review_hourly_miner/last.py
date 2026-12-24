"""Honest total with December, what is left after existing books, market exposure, top 50 only."""
from attack2 import *
from my_run import _mm
rd = lambda p: (lambda s: s.set_axis(pd.DatetimeIndex(pd.to_datetime(s.index, utc=True))))(pd.read_csv(p, index_col=0).iloc[:, 0]); RS = ME.parents[1]
d = rd(D / "median_run.csv"); full = pd.concat([d, rd(D / "december.csv")]); full.rename("ret").rename_axis("date").to_csv(ME / "returns_six_corrected.csv", date_format="%Y-%m-%d"); print("with December 1-21:", stats(full, b="2026-12-21")); r21 = d.rolling(21).sum().dropna(); print("21-day stretches since 2022 at least as bad as December", round((r21 <= full["2026-12-01":].sum()).mean(), 4), "worst", round(r21.min(), 3))
mk = pd.Series(np.load(D / "mk.npy"), ix).resample("D").sum(); account(np.zeros((G, N), np.float32), .1, 0, h0=T - 24); bt = pd.Series(_mm["R"][pos["BTCUSDT"]].astype(float), ix).resample("D").sum()
def left(nm, ys):
    J = pd.concat([d.resample("W").sum()] + [y.resample("W").sum() for y in ys], axis=1).dropna(); A = np.c_[np.ones(len(J)), J.iloc[:, 1:]]; b, *_ = np.linalg.lstsq(A, J.iloc[:, 0], rcond=None); e = J.iloc[:, 0] - A @ b; se = np.sqrt(e.var(ddof=A.shape[1]) * np.linalg.inv(A.T @ A)[0, 0]); print(nm, "slopes", b[1:].round(2), "left a year", round(b[0] * 5200, 1), "t", round(b[0] / se, 2), "weeks", len(J))
left("average coin + BTC", [mk, bt]); B = [RS / "round20/review_alpha_miner/returns_miner_all_corrected.csv", RS / "round19/flowbook/returns_flow_machine.csv", RS / "round19/ml_crypto/returns_ml_average_gross1.csv"]; left("Miner All corrected", [rd(B[0])]); left("Miner All + Flow Machine + ML average", [rd(b) for b in B])
q = np.array(S); med = pd.DataFrame(np.array([0])); zp = np.load(D / "lab_six_past.npy"); qv = np.zeros((T // 24, N), np.float32)
for i, s in enumerate(syms): z = pd.read_parquet(RS / f"round16/p2_data/binance/1h/{s}.parquet", columns=["quote_volume"]).quote_volume; z = z.groupby(z.index.floor("D")).sum(); qv[:, i] = z.reindex(ix[::24]).fillna(0)
md = pd.DataFrame(qv).rolling(30, min_periods=20).median().shift(1); rk = md.rank(axis=1, ascending=False).to_numpy()[np.repeat(np.arange(T // 24), 6)]
def half(m):  # keep the coins, make both sides equal again
    x = np.where(m, zp, 0); l, s = np.maximum(x, 0).sum(1, keepdims=True), -np.minimum(x, 0).sum(1, keepdims=True); return norm(np.where(x > 0, x / np.where(l > 0, l, np.inf), x / np.where(s > 0, s, np.inf)) * .5 * ((l > 0) & (s > 0)))
for n, m in (("top 50 only", rk <= 50), ("ranks 51-100 only", rk > 50)):
    show(n, jit(half(m).astype(np.float32), 6)[1])
