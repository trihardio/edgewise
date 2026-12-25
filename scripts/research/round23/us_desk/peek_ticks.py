"""What do LSE ticks hold after hours: trades only, or bid and ask? Three evening reports and one opening."""
import sys, pandas as pd; from pathlib import Path
sys.path.insert(0, "src"); from lemma.data import lse
D = Path(__file__).resolve().parent / "data"; c = lse.client(); print(c.usage()["rows"]); f = pd.read_parquet(D / "fetch.parquet"); f = f[f.eve & (f.day < "2026-03-01")].sort_values("day").tail(3); utc = lambda t: pd.Timestamp(t).tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
for r in f.itertuples():
    for a, s in ((r.et + pd.Timedelta(minutes=15), 300), (r.day + pd.Timedelta(minutes=569, seconds=58), 12)):
        try: q = pd.DataFrame(c.rows("us_stocks", r.ls, "tick", utc(a), utc(a + pd.Timedelta(seconds=s))))
        except Exception as e: print(r.ls, a, str(e)[:150]); continue
        print(r.ls, a, len(q), q.kind.value_counts().to_dict() if len(q) else ""); print(q.groupby("kind").head(2).to_string() if len(q) else "")
