"""The flow and learned books month by month in 2026, December from the live code's replay."""
import env, pandas as pd, accounts as ac
R = ac.load(); X = pd.read_csv(env.HERE / "december_daily.csv", index_col=0, parse_dates=True); T = {v[0]: k for k, v in ac.A.items()}
o = {}
for n in ("flow_v2", "flow_machine", "ml_book", "ml_picker", "miner_all", "big_money_lean", "lean_all", "lean_okx"):
    r = R[T[n]]; r = pd.concat([r[r.index < "2026-12-01"], X[n].dropna()]); m = 100 * ((1 + r).resample("ME").prod() - 1); o[n] = m["2026"]
    h = m[:"2026-11"]; o[n]["share worse"] = 100 * (h < m.iloc[-1]).mean()
t = pd.DataFrame(o); t.index = [str(i)[:7] for i in t.index]; print(t.round(1).to_csv(sep=" "))
z = pd.DataFrame({n: pd.concat([R[T[n]][lambda s: s.index < "2026-12-01"], X[n].dropna()]) for n in ("flow_v2", "flow_machine", "ml_book", "miner_all")}).dropna()["2022":]; g = (z / z.std()).mean(axis=1); s = g.rolling(24).sum(); print("the four flow books together at equal risk: December's 24 days worse than %.0f%% of 24-day windows" % (100 * (s.iloc[-1] < s[:-24]).mean()))
