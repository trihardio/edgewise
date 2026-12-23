from core import *
sh = lambda x: tuple(float(stats(x)[k]) for k in ("cagr", "sh", "dd")); I = [q - 1 for q in QS if DAYS[q] >= pd.Timestamp("2021-01-01")]
alive = set(C.columns[TR.iloc[-20:].any().values]); print("codes ever", C.shape[1], "trading in December 2026", len(alive))
E = [(i, list(score(i).index)) for i in I]; r, t = run(E); print("all names", sh(r), "| survivors only", sh(run([(i, [c for c in s if c in alive]) for i, s in E])[0]), "picked names now dead or silent", sorted(set(t.code) - alive))
t = pd.read_csv(D / "trades.csv", parse_dates=["buy", "sell"]); g = [(c, str(d.date()), round(v, 2)) for c, b, s in zip(t.code, t.buy, t.sell) for d, v in RN[c][b:s].items() if abs(v) > .36]; print("held days beyond any price limit", g)
print("held days with a split or rights factor", [(c, str(d.date()), round(v, 3)) for c, b, s in zip(t.code, t.buy, t.sell) for d, v in F[c][b:s].items() if abs(v - 1) > .001 and d > b][:10])
z = t.sell.values != np.array([DAYS[min(DAYS.get_loc(b) + 15, len(DAYS) - 1)] for b in t.buy]); print("late exits", int(z.sum()), t[z][["code", "buy", "sell", "ret"]].to_dict("records")[:4])
i = [k for k in I]; stale = [((DAYS[k] - [d for d in IB.index if MADE[d] < DAYS[k] + pd.Timedelta(hours=16)][-1]).days) for k in i]; print("age of the KSEI file in days", stale)
