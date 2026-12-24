"""Is the Gate Crowd Book a new bet? Weekly and daily correlation with this round's coin books and the live ones, alpha over them, equal-risk mixes."""
from base import *
from f1 import rep
R22 = HERE.parent; rd = lambda p: (lambda s: s[~s.index.duplicated()])(pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0])
B = {"lean_all_exch": R22 / "review_coin_books_2/returns_lean_all_exchanges_all_coins.csv", "crowd_fade": R22 / "review_coin_books_2/returns_crowd_fade_rebuilt.csv", "coin_picks": R22 / "picks_coins/returns_coin_pick_book.csv", "flow_v2": RS / "round19/flowbook/returns_flow_v2.csv", "ml_average": RS / "round19/ml_crypto/returns_ml_average_gross1.csv", "winner_picker": RS / "round19/ml_crypto/returns_ml_picker_average_gross1.csv", "miner_all": RS / "round20/review_alpha_miner/returns_miner_all_corrected.csv"}
def norm(s): s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize() if s.index.tz is None else s.index.tz_convert(None).normalize(); return s
d = pd.DataFrame({k: norm(rd(v)) for k, v in B.items()}); N = {"gate_crowd": "returns_gate_crowd3.csv", "forced_side": "returns_forced_side_rolling.csv", "hl_share": "returns_hyperliquid_share.csv", "crowd_map": "returns_crowd_map.csv"}
for k, v in N.items(): d[k] = norm(rd(HERE / v))
sh = lambda s: s.mean() / s.std() * 52 ** .5
for a in ("2024-01-01", "2024-07-01"):
    x = d[a:].dropna(axis=1, thresh=int(.95 * len(d[a:]))).dropna(); w = (1 + x).resample("W").prod() - 1; print("\nfrom", a, "weeks", len(w), "to", w.index[-1].date()); print(pd.DataFrame({"sh": w.apply(sh), **{f"corr_{k}": w.corr()[k] for k in N if k in w}}).round(2).to_string())
    old = [k for k in B if k in w]; q = w / w.std()
    for k in N:
        if k not in w: continue
        A = np.column_stack([np.ones(len(w)), q[old].to_numpy()]); b, *_ = np.linalg.lstsq(A, q[k], rcond=None); e = q[k] - A @ b; se = (e.var(ddof=A.shape[1]) * np.linalg.inv(A.T @ A)[0, 0]) ** .5
        print(f"{k}: alpha over the {len(old)} older books together, yearly Sharpe {b[0]*52**.5:.2f}, t {b[0]/se:.2f}; equal-risk mix {sh(q[old].mean(axis=1)):.2f} -> {sh(q[old+[k]].mean(axis=1)):.2f}")
    for k in old: 
        A = np.column_stack([np.ones(len(w)), q[k]]); b, *_ = np.linalg.lstsq(A, q.gate_crowd, rcond=None); e = q.gate_crowd - A @ b; se = (e.var(ddof=2) * np.linalg.inv(A.T @ A)[0, 0]) ** .5; print(f"   gate_crowd over {k}: alpha Sharpe {b[0]*52**.5:.2f} t {b[0]/se:.2f}; {k} {sh(q[k]):.2f}, half and half {sh(q[k]+q.gate_crowd):.2f}")
    print(w.groupby(w.index.year).apply(lambda g: g.apply(sh)).round(1).to_string())
