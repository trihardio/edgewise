"""Nasdaq-100 joiners and leavers 2010-2026 with the day the notice was public. -> data/events.parquet
 ann = calendar day of the release (US evening releases carry that day, copies dated a day later keep the later day: we may be a day late, never early).
 kind: annual (December change), swap (replacement during the year), quarter (June 2026 on), spin (spin-off, class or merger line, no buying by funds), fast (fast entry)."""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; D = H / "data"; R22 = H.parent
ch = pd.read_csv(R22 / "ndx_rotation/data/changes.csv", keep_default_na=False, parse_dates=["date"]); ch = ch[ch.date >= "2010-01-01"].copy()
# announcement by effective date. Source: references of Wikipedia's change table (data/ref_by_event.txt) and Nasdaq's dated releases as quoted by news copies (web search, 24 Dec 2026)
A = {k: v for k, v in (x.split(">") for x in """2026-12-21>2026-12-11 2026-10-09>2026-10-01 2026-07-07>2026-06-26 2026-06-22>2026-06-11 2026-05-18>2026-05-08 2026-04-20>2026-04-10 2026-01-20>2026-01-09
2025-12-22>2025-12-12 2025-07-28>2025-07-18 2025-05-19>2025-05-09 2024-12-23>2024-12-13 2024-11-18>2024-11-08 2024-07-22>2024-07-12 2024-06-24>2024-06-13 2024-03-18>2024-03-08 2023-12-18>2023-12-08 2023-12-14>2023-12-12
2023-07-17>2023-07-12 2023-06-20>2023-06-14 2023-06-07>2023-05-30 2022-12-19>2022-12-09 2022-11-21>2022-11-12 2022-02-22>2022-02-10 2022-01-24>2022-01-13 2021-12-20>2021-12-10 2021-08-26>2021-08-24 2021-07-21>2021-07-14
2020-12-21>2020-12-11 2020-10-19>2020-10-10 2020-08-24>2020-08-14 2020-07-20>2020-07-13 2020-06-22>2020-06-12 2020-04-30>2020-04-23 2020-04-20>2020-04-10 2019-12-23>2019-12-13 2019-11-21>2019-11-18 2018-12-24>2018-12-14
2018-11-19>2018-11-10 2018-11-05>2018-10-26 2018-07-23>2018-07-17 2017-12-18>2017-12-08 2017-10-23>2017-10-13 2017-06-19>2017-06-10 2017-04-24>2017-04-13 2017-03-20>2017-03-10 2017-02-07>2017-01-30 2016-12-19>2016-12-09
2016-10-19>2016-10-11 2016-07-18>2016-07-09 2016-06-20>2016-06-10 2016-03-16>2016-03-09 2016-02-16>2016-02-12 2015-12-21>2015-12-11 2015-11-11>2015-11-03 2015-10-07>2015-09-29 2015-08-03>2015-07-29 2015-07-29>2015-07-23
2015-03-23>2015-03-13 2014-12-22>2014-12-12 2013-12-23>2013-12-13 2013-07-15>2013-07-09 2013-06-06>2013-05-31 2013-06-05>2013-05-29 2012-12-24>2012-12-14 2012-12-12>2012-12-05 2012-07-23>2012-07-13 2012-05-30>2012-05-23
2012-04-23>2012-04-14 2011-12-19>2011-12-09 2011-12-06>2011-12-01 2011-07-15>2011-07-08 2011-05-27>2011-05-21 2011-04-04>2011-03-30 2010-12-20>2010-12-10""".split())}
rows = []
for r in ch.itertuples():
    e = str(r.date.date()); w = r.why.lower(); a = A.get(e)
    k = "annual" if e[5:7] == "12" and int(e[8:]) >= 18 else "swap"
    if e == "2023-12-14": k = "annual"
    if e == "2026-06-22": k = "quarter"
    for s, t, n in (("add", r.add, r.add_name), ("rem", r.rem, r.rem_name)):
        if t: rows.append((e, a, s, t, n, k, r.why[:160]))
v = pd.DataFrame(rows, columns=["eff", "ann", "side", "t", "name", "kind", "why"])
v.loc[(v.eff == "2026-07-07") | ((v.eff == "2026-12-21") & (v.t == "ANT")), "kind"] = "fast"
v.loc[(v.eff == "2026-12-21") & (v.t == "ANT"), "ann"] = "2026-12-03"
v.loc[(v.eff == "2023-12-14") & (v.side == "add"), "eff"] = "2023-12-18"
d = v.why.str.contains("acqui|merg|spin|spun|transfer|private|buyout|combin|moved|bankrupt|split|REIT|domicil|delist|class", case=False)
v["deal"] = d & (v.side == "rem") & ~v.kind.isin(["annual", "quarter"]); v["spin"] = (v.side == "add") & v.why.str.contains("spin|spun|class|tracking", case=False) & v.ann.isna()
v.to_parquet(D / "events.parquet"); print(v.groupby(["kind", "side"]).agg(n=("t", "size"), dates=("eff", "nunique"), known=("ann", "count"), deal=("deal", "sum")))
print("no notice day:", v[v.ann.isna()].groupby("eff").t.apply(",".join).to_dict())
print("removed, during the year, no deal:", v[(v.side == "rem") & (v.kind == "swap") & ~v.deal][["eff", "t", "why"]].to_string(max_colwidth=60, header=False, index=False))
