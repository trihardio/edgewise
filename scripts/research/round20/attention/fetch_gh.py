"""GitHub activity of each coin's organisation, one row per owner and UTC day (event time; the public feed is minutes late): stars, forks, pushes, people pushing, pull requests, issues.
default.github_events to 2026-08 (stars thin out from 2026-05: a hole in the copy), datasets.github_events from 2026-09."""
import sys; sys.dont_write_bytecode = True
import time
from pathlib import Path
import pandas as pd
from ch import q, esc
ME = Path(__file__).parent; D = ME / "data/gh"; D.mkdir(exist_ok=True); m = pd.read_csv(ME / "data/map_coin.csv", keep_default_na=False)
own = sorted({g for x in m.gh for g in x.split("|")[:3] if g}); L = ",".join(f"'{esc(o)}'" for o in own); print(len(own), "owners", flush=True)
for y in range(2019, 2027):
    for k, (tb, a, b) in enumerate((("default", f"{y}-01-01", "2026-09-01" if y == 2026 else f"{y + 1}-01-01"), ("datasets", "2026-09-01", "2026-12-23"))):
        f = D / f"{y}_{k}.parquet"
        if f.exists() or (k and y < 2026): continue
        t0 = time.time(); x = q(f"""select lower(splitByChar('/',repo_name)[1]) o, toDate(created_at) d, countIf(event_type='WatchEvent') star, countIf(event_type='ForkEvent') fork, countIf(event_type='PushEvent') push, uniqExactIf(actor_login,event_type='PushEvent') devs,
 countIf(event_type='PullRequestEvent') pr, countIf(event_type='IssuesEvent') iss, uniqExact(actor_login) ppl from {tb}.github_events where event_type in ('WatchEvent','ForkEvent','PushEvent','PullRequestEvent','IssuesEvent') and created_at>='{a}' and created_at<'{b}' and o in ({L}) group by o, d order by o, d""")
        x.to_parquet(f); print(y, k, len(x), x.o.nunique(), round(time.time() - t0), "s", flush=True)
a = pd.concat([pd.read_parquet(p) for p in D.glob("*.parquet")]); a["d"] = pd.to_datetime(a.d); a.to_parquet(ME / "data/gh.parquet"); print("done", len(a), a.o.nunique())
