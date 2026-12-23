"""Which coins ever had an English Wikipedia article, deleted ones included? Views in 23 sample weeks for every perp's name with every usual suffix (a title without an article gets no page views)."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import pandas as pd
from ch import q, esc
ME = Path(__file__).parent; m = pd.read_csv(ME / "data/map_coin.csv", keep_default_na=False); SUF = ["", " (cryptocurrency)", " (blockchain)", " (blockchain platform)", " (cryptocurrency platform)", " (platform)", " (protocol)", " (company)", " (finance)", " (token)", " (digital currency)", " (software)", " (distributed ledger)", " Network", " Protocol", " (network)", " (technology)", " coin", " (meme coin)", " (memecoin)", " Finance", " Labs", " Foundation", " (cryptocurrency exchange)", " (video game)"]
r = {(b, (n + s).replace(" ", "_")) for b, n in zip(m.base, m.name) if n for s in SUF} | {(b, b + s.replace(" ", "_")) for b in m.base if len(b) > 3 for s in SUF[1:5]}; P = sorted({p for _, p in r}); print(len(P), "titles")
W = pd.date_range("2017-01-09", "2026-11-30", freq="26W"); when = " or ".join(f"(time>='{w:%Y-%m-%d} 00:00:00' and time<'{w + pd.Timedelta(days=7):%Y-%m-%d} 00:00:00')" for w in W); out = []
for i in range(0, len(P), 2000):
    f = ME / f"data/prod/coin_{i}.parquet"
    if not f.exists(): L = ",".join(f"'{esc(p)}'" for p in P[i:i + 2000]); d = q(f"select path, toStartOfWeek(time,1) w, sum(hits) h from datasets.wikistat where path in ({L}) and project='en' and ({when}) group by path, w"); d.to_parquet(f); print(i, len(d), flush=True)
    out.append(pd.read_parquet(f))
a = pd.concat(out).merge(pd.DataFrame(sorted(r), columns=["base", "path"]), on="path"); a = a[a.h >= 21]; g = a.groupby(["base", "path"]).agg(weeks=("h", "size"), med=("h", "median"), first=("w", "min"), last=("w", "max")).reset_index(); g.to_csv(ME / "data/coin_titles.csv", index=False)
old = set(pd.read_csv(ME / "data/map_coinwiki.csv").id); s = g[g.path.str.contains(r"\(|coin|Network|Protocol|Labs|Finance|Foundation")]; print("with a suffix, not in my map:"); print("; ".join(f"{x.base}={x.path}[{x.weeks}w {x.med:.0f} {x['first'].year}-{x['last'].year}]" for _, x in s[~s.base.isin(old)].iterrows())); p = g[~g.path.str.contains(r"\(")]; print("plain:", "; ".join(f"{x.base}={x.path}[{x.weeks} {x.med:.0f}]" for _, x in p[~p.base.isin(old)].sort_values("med").iterrows())[:3000])
