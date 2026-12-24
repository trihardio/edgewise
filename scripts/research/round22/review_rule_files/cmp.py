"""Against the paper book it copies (52-week Leaders, reviewer's version of round 19), the lab's own files, and the green share."""
import numpy as np, pandas as pd
from yhl import H, stats, years
g = lambda f: pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0]
r19 = H.parents[1] / "round19"; d = dict(lab_chain=g(H.parent / "rule_files/returns_year_high_leaders.csv"), lab_file=g(H.parent / "rule_files/returns_year_high_leaders_yaml.csv"), mine_fixed=g(H / "returns_yhl_rebuilt_fixed.csv"), leaders_reviewer=g(r19 / "review_idx52w/returns_rebuilt_best_40.csv"), leaders_lab=g(r19 / "idx52w/returns_leaders_rolling.csv"))
for n in ("returns_year_high_leaders_corrected.csv", "returns_year_high_leaders_first_grid.csv"):
    if (H / n).exists(): d[n[8:-4]] = g(H / n)
D = pd.DataFrame(d).loc["2013-01-02":].dropna(); print(len(D), D.index[0].date(), D.index[-1].date()); print(D.corr().round(2).to_string())
for c in D: print(c, {k: float(v) for k, v in stats(D[c]).items()}, {k: round(float(v)) for k, v in years(D[c]).items()})
L = D.leaders_reviewer
for c in ("lab_chain", "year_high_leaders_corrected"):
    b = D[c].cov(L) / L.var(); e = D[c] - b * L; print(c, "on Leaders: beta", round(b, 2), "extra a year", round(100 * e.mean() * 242, 1), "t", round(e.mean() / e.std() * len(e) ** .5, 2), "| half and half", {k: float(v) for k, v in stats((D[c] + L) / 2).items()})
for c in ("lab_chain", "mine_fixed"):
    s = D[c]; w = lambda f: round(100 * float((s.groupby(pd.Grouper(freq=f)).apply(lambda x: (1 + x).prod() - 1) > 1e-9).mean())); print(c, "green days", round(100 * float((s > 1e-9).mean())), "weeks", w("W"), "months", w("ME"), "worst", s.idxmin().date(), round(100 * s.min(), 1))
