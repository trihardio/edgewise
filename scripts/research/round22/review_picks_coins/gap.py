"""Where my figure and the lab's part: the lab's score of one version (families, t over 1, plus 14 days) in my account, against its own returns and my score of the same version."""
import numpy as np, pandas as pd, pick as P
L = P.H.parent / "picks_coins/data"; keys = pd.read_parquet(L / "coins.parquet").key.tolist(); d2 = pd.date_range("2020-01-01", "2026-12-21")
x = pd.DataFrame(np.load(L / "blind_score_clean.npy"), d2, keys).reindex(index=P.days, columns=["binance:" + s for s in P.S]).to_numpy("float32")
R = pd.read_parquet(L / "blind16_clean.parquet"); R.index = pd.DatetimeIndex(R.index).tz_localize(None); R = R["2022":]; c = pd.read_csv(P.H.parent / "picks_coins/returns_coin_pick_book.csv", index_col=0, parse_dates=True).ret
print("lab file equals the mean of its 16 versions:", bool(np.allclose(c.to_numpy(), R.mean(axis=1).to_numpy(), atol=1e-9)), len(c), "days")
s = lambda n, r: print(f"{n:44s}", {k: float(v) for k, v in P.st(r).items()}, flush=True)
v = R["family 1.0 today+14 days"]; Z = np.load(P.D / "Z.npy"); s("lab score, lab account", v); U0 = P.U.copy(); have = np.isfinite(x); print("slice: lab", int(have[P.I0:].sum()), "mine", int(U0[P.I0:].sum()), "both", int((have & U0)[P.I0:].sum()))
P.U[:] = have & np.isfinite(P.um); q = np.where(have, x, 0); m = P.run(q, net=True); s("lab score, my account", m); s("lab score, my account, no netting", P.run(q)); print("daily corr", round(float(pd.concat([m, v], axis=1).dropna().corr().iloc[0, 1]), 4)); P.U[:] = U0
s("my score of that version, my account", P.run(Z[14], net=True))
same = [len(set(a) & set(b)) for i in range(P.I0, P.I1, 7) for a, b in zip(P.picks(Z[14], i), P.picks(q, i))]; print("of 10 picks a side the same:", round(float(np.mean(same)), 1))
T = pd.read_parquet(P.D / "trades.parquet"); T = T[P.days[T.i] >= "2021-12-31"]; e = T.groupby(["sym", "side", T.i // 14]).pnl.sum() / 16; print("worst coin in two weeks, share of the account", e.nsmallest(5).round(4).to_dict())
