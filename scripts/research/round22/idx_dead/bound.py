"""The companies still missing before 2020: how much could they have cost? hits = companies that left x share that was still tradable when it stopped x share of such stops a book was holding."""
import json, pathlib, numpy as np, pandas as pd
from scipy.stats import chi2
H = pathlib.Path("scripts/research/round22/idx_dead"); O = H / "data/out"; s = pd.read_csv(H / "stops.csv", parse_dates=["stop", "back"]); n = pd.read_parquet(H / "data/names.parquet"); d = pd.read_csv(H / "dead.csv", index_col=0, parse_dates=["last_trade"]); d = d[d.last_trade >= "2020-01-01"]
end = s[s.back.isna()]; share = len(end) / len(d); up = lambda k, m: chi2.ppf(.95, 2 * k + 2) / 2 / m
q = pd.read_csv(H / "data/delisted_2009_2020.csv"); left = int(((q.year >= 2011) & (q.year < 2020)).sum()) + 10; print("stopped for good since 2020", len(d), "still tradable on the last day", len(end), f"{share:.0%}", "| stops of tradable stocks since 2011", len(s), "| companies still missing 2011-19", left)
held = {}
for b, five in (("52-week Leaders", 0), ("Leaders Five", 1)):
    X = {}; [X.update(json.load(open(f))) for f in sorted(O.glob("L_new_1.0_*_dead.json"))]; X = {k: v for k, v in X.items() if ("|N5|py|" in k) == bool(five)}; e = [w for v in X.values() for w in v if w[1] >= "2011"]; held[b] = (len(e) / len(X), np.mean([w[2] for w in e]) if e else 0); print(b, "versions", len(X), "write-downs a version", round(len(e) / len(X), 2), "mean weight", round(held[b][1], 3), "names", pd.Series([w[0] for w in e]).value_counts().head(8).to_dict())
held |= {"Neural Rank": (0, .1), "Neural Three": (0, .333), "Vote": (1, .05), "Trend State": (3, .1), "Rescue": (3, .1)}
for b, (k, w) in held.items():
    lo, hi = left * share * k / len(s), left * 1. * up(k, len(s)); print(f"{b:16} holdings that stopped {k:.1f} of {len(s)}, weight {w:.2f} | expected hits 2011-19 {lo:.2f}: costs {100 * lo * w / 9 * .5:.2f} / {100 * lo * w / 9 * .9:.2f} / {100 * lo * w / 9:.2f} points a year at -50/-90/-100% | worst case (every one tradable to the last day, 95% upper rate) {hi:.1f} hits: {100 * hi * w / 9 * .5:.1f} / {100 * hi * w / 9 * .9:.1f} / {100 * hi * w / 9:.1f}")
