"""What the Forced-Side Book adds to the coin books already on paper: equal-risk mix with and without it, weekly, 2024 on."""
from g4 import *
R = pd.read_parquet(D / "grid_forced.parquet"); c = []
for y in (2024, 2025, 2026):
    pick = R[R.index.year < y].apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(50).index; c.append(R[R.index.year == y][pick].mean(axis=1))
f = pd.concat(c); f.rename("ret").rename_axis("date").to_csv(HERE / "returns_forced_side_rolling.csv")
if len(sys.argv) > 1: f = rd(sys.argv[1])
B = {"flow_v2": "round19/flowbook/returns_flow_v2.csv", "ml_average": "round19/ml_crypto/returns_ml_average_gross1.csv", "winner_picker": "round19/ml_crypto/returns_ml_picker_average_gross1.csv", "miner_all": "round20/review_alpha_miner/returns_miner_all_corrected.csv", "big_money_lean": "round20/insider_crypto/returns_big_money_lean.csv"}
d = pd.DataFrame({k: rd(RS / v) for k, v in B.items()}); d["forced"] = f; d = d["2024":].dropna(); w = (1 + d).resample("W").prod() - 1; sh = lambda s: s.mean() / s.std() * 52 ** .5
print("weeks", len(w), w.index[0].date(), w.index[-1].date()); print("weekly Sharpe", w.apply(sh).round(2).to_dict()); print("corr with forced", w.corr().forced.round(2).to_dict())
q = w / w.std(); old = q.drop(columns="forced").mean(axis=1); new = q.mean(axis=1); print("mix of five", round(sh(old), 2), "with forced", round(sh(new), 2)); a = q.flow_v2; print("flow_v2 alone", round(sh(a), 2), "half forced", round(sh((a + q.forced) / 2), 2))
z = old / old.std(); A = np.column_stack([np.ones(len(z)), z]); y = q.forced; b, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ b; se = (e.var(ddof=2) * np.linalg.inv(A.T @ A)[0, 0]) ** .5; print("alpha over the mix, Sharpe units", round(b[0] * 52 ** .5, 2), "t", round(b[0] / se, 2))
for yr, g in w.groupby(w.index.year): print(yr, g.apply(sh).round(1).to_dict())
