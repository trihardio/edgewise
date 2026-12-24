"""What the hourly book adds: equal-risk mix (each book scaled by its own trailing 90-day swing) of round 19's four coin books and the corrected Miner All, with and without it."""
from hm import *
R = ME.parents[1]; f = {"flow": "round19/flowbook/returns_flow_machine.csv", "flow2": "round19/flowbook/returns_flow_v2.csv", "ml": "round19/ml_crypto/returns_ml_average_gross1.csv", "picker": "round19/ml_crypto/returns_ml_picker_average_gross1.csv", "miner": "round20/review_alpha_miner/returns_miner_all_corrected.csv"}
def rd(p): d = pd.read_csv(p); return pd.Series(d.iloc[:, 1].to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True).dt.tz_localize(None).dt.normalize())
A = pd.DataFrame({k: rd(R / p) for k, p in f.items()})["2022":"2026-11-30"].fillna(0)
for a in sys.argv[1:]: A[a] = rd(ME / f"returns_{a}.csv")
S = A * (.15 / 365 ** .5 / A.rolling(90, min_periods=30).std().shift(1)).clip(upper=4); S = S["2022-04":]; old = list(f)
for nm, cs in [("five old books", old)] + [(f"plus {a}", old + [a]) for a in sys.argv[1:]] + [("four books without miner", old[:-1])] + [(f"four plus {a}", old[:-1] + [a]) for a in sys.argv[1:]]: x = S[cs].mean(axis=1); s = stat(x); print(f"{nm:30} sr {s['sr']:.2f} cagr {s['cagr']:.1f} fall {s['dd']:.1f} | {years(x)}")
