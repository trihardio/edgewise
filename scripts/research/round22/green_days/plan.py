"""What each book should be expected to earn after round 21's cut for luck (lowest of: shrunk for few years and hindsight, mean less 1.75 standard errors, its reviewer's number), and what it loses per 1x at the worst prices of 10 October 2025."""
import sys
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round21/portfolio"))
import mix21 as X
R = X.load(1); T = X.plan(R); T["crash"] = pd.Series({n: X.CRASH.get(n, .3) for n in T.index}); T.to_csv(H / "data/plan.csv", float_format="%.5f")
print((100 * T[["mean", "a", "b", "c", "plan"]]).join(T[["years", "crash"]]).round(1).sort_values("plan", ascending=False).to_string())
