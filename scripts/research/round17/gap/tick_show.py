import sys
import pandas as pd
from common import H
Z = (0, 1, 2, 5, 10, 30, 60)
for v in sys.argv[1:]:
    t = pd.read_parquet(H / f"cache/tick_{v}.parquet")
    for nm, z in (("2020-21", t[t.t.dt.year < 2022]), ("2022-23", t[t.t.dt.year.isin([2022, 2023])]), ("2024-26", t[t.t.dt.year >= 2024])):
        if len(z):
            print(v, nm, "n", len(z), "| gap % after s", {c: round(z[f"g{c}"].mean() * 100, 2) for c in (0, 1, 2, 5, 10, 30, 60)})
            for k, l in (("net", "worst price of the second"), ("mid", "last price of the second ")):
                print(f"   {l}", {c: f"{z[f'{k}{c}'].mean()*100:+.2f}/{(z[f'{k}{c}'] > 0).mean()*100:.0f}%" for c in Z}, "median hold min", round(z.min5.median(), 1))
