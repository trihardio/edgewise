"""The three return files give the numbers of report.md."""
import pathlib, pandas as pd
WANT = {"returns_rebuilt_vote_book_sooner": (35.0, 2.46, 16.9), "returns_repaired_vote_book_sooner": (32.1, 2.34, 17.9), "returns_repaired_neural_three_five_days": (42.6, 1.58, 32.6)}
for f, w in WANT.items():
    r = pd.read_csv(pathlib.Path(__file__).with_name(f + ".csv"), parse_dates=["date"]).set_index("date").ret; e = (1 + r).cumprod(); g = (round(100 * (e.iloc[-1] ** (365.25 / (r.index[-1] - r.index[0]).days) - 1), 1), round(r.mean() / r.std() * 243 ** .5, 2), round(-100 * (e / e.cummax().clip(lower=1) - 1).min(), 1))
    print(f, len(r), g); assert len(r) == 3862 and not r.isna().any() and all(abs(a - b) <= .11 for a, b in zip(g, w)), (g, w)
