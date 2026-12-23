"""Corrected return files: c6_facts.py file.csv ... Weekly t, without the best year, what is left after round 19's four coin books, block-bootstrap range, leverage."""
import sys
import numpy as np, pandas as pd
R19 = "../../round19/"; A = {}
for k, f in {"flow_machine": "flowbook/returns_flow_machine.csv", "flow_v2": "flowbook/returns_flow_v2.csv", "ml_avg": "ml_crypto/returns_ml_average_gross1.csv", "picker": "ml_crypto/returns_ml_picker_average_gross1.csv"}.items():
    d = pd.read_csv(R19 + f); A[k] = pd.Series(d.iloc[:, 1].to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True).dt.tz_localize(None).dt.normalize())
A = pd.DataFrame(A)["2022":"2026-11-30"].fillna(0); wk = lambda s: (1 + s).resample("W").prod() - 1  # noqa: E731
sr = lambda x: x.mean() / x.std() * 365 ** .5  # noqa: E731
def st(x): e = (1 + x).cumprod(); return dict(cagr=round(100 * (e.iloc[-1] ** (365 / len(x)) - 1), 1), sr=round(sr(x), 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1))
for f in sys.argv[1:]:
    z = pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0]; x = z[:"2026-11-30"]; w = wk(x); by = x.resample("YE").sum().idxmax().year; g = np.random.default_rng(1); v = x.to_numpy(); n = len(v)
    print("\n" + f, st(x), {int(y): round(100 * ((1 + q).prod() - 1), 1) for y, q in x.groupby(x.index.year)}, "| December", round(100 * ((1 + z["2026-12-01":]).prod() - 1), 2))
    print("  weekly t", round(w.mean() / w.std() * len(w) ** .5, 2), "weeks up", round((w > 0).mean(), 2), "| without", by, st(x[x.index.year != by]), "| days", n)
    X = A.apply(wk).reindex(w.index).fillna(0); Q = np.column_stack([np.ones(len(w)), X]); c, *_ = np.linalg.lstsq(Q, w, rcond=None); e = w - Q[:, 1:] @ c[1:]
    print("  left after round 19's four coin books", round(e.mean() * 5200, 1), "% a year, t", round(e.mean() / e.std() * len(e) ** .5, 2), "| daily correlation", A.corrwith(x).round(2).to_dict())
    draw = lambda L: v[(g.integers(0, n - 20, n // 20 + 1)[:, None] + np.arange(20)).ravel()] * L  # noqa: E731
    b = [draw(1) for _ in range(3000)]; s = np.array([q.mean() / q.std() * 365 ** .5 for q in b]); print("  Sharpe 90% range", np.percentile(s, [5, 95]).round(2), "chance of a loss over the period", round(np.mean([np.prod(1 + q) < 1 for q in b]), 3))
    for L in (2, 3): print(f"  {L}x", st(L * x), "chance of losing half", round(np.mean([np.cumprod(1 + draw(L)).min() < .5 for _ in range(3000)]), 3))
