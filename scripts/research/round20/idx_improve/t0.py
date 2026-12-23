"""First look: round 19's IDX books as published by the reviewers, alone and mixed."""
import pandas as pd, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parents[2] / "round19"
fs = {"lead40_lab": "idx52w/returns_leaders_rolling.csv", "lead40": "review_idx52w/returns_rebuilt_best_40.csv", "lead1": "review_idx52w/returns_rebuilt_single_rule.csv", "five": "review_idx52w/returns_rebuilt_five_pyramid.csv", "nr": "review_ml_idx/returns_rebuilt_neural_rank_book.csv", "nr_lab": "ml_idx/returns_neural_rank_book.csv", "n3": "review_ml_idx/returns_rebuilt_neural_three.csv", "trend": "review_rescue_stocks/returns_trend_splice.csv", "trend_lab": "rescue_stocks/returns_idx_trend_state_book.csv", "resc": "review_rescue_stocks/returns_rescue_splice.csv", "event": "review_events/returns_idx_event_book_rebuilt.csv", "event_lab": "events/returns_idx_event_book.csv"}
def st(r):
    e = (1 + r).cumprod(); dd = -(e / e.cummax().clip(lower=1) - 1).min() * 100; c = 100 * (e.iloc[-1] ** (243 / len(r)) - 1); return f"cagr {c:5.1f} sh {r.mean() / r.std() * 243 ** .5:.2f} dd {dd:4.1f} mar {c / dd:.2f}"
D = {}
for k, f in fs.items():
    d = pd.read_csv(R / f); d.index = pd.to_datetime(d.iloc[:, 0]); D[k] = d.iloc[:, 1].astype(float); print(f"{k:11s}", D[k].index[0].date(), D[k].index[-1].date(), st(D[k]), "| 2021+", st(D[k]["2021":]))
X = pd.DataFrame(D); m = ["lead40", "lead1", "five", "nr", "n3", "trend", "resc", "event"]
w = (1 + X[m].fillna(0)).resample("W").prod() - 1; print(w["2011":].corr().round(2).to_string()); print(w["2024":].corr().round(2).to_string())
Y = X["2011":"2026-12-11"].fillna(0)
for c in (["lead40", "nr"], ["lead40", "nr", "trend"], ["lead1", "nr", "trend"], ["lead40", "nr", "n3", "trend"], ["lead40", "nr", "trend", "event"], ["nr", "n3", "event"]):
    q = Y[c].mean(axis=1); print("+".join(c), st(q), "| 2021+", st(q["2021":]), "| 2024+", st(q["2024":]))
