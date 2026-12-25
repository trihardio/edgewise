"""First look: 8-K mentions of a refusal, a trial that failed or passed (phrases already on disk) at drug companies."""
from ev import *
K8 = pd.read_parquet(UT / "k8.parquet", columns=["an", "j", "k", "items", "et"])
for n in ("crl", "trialmiss", "trialhit"):
    q = pd.concat([pd.read_parquet(x) for x in sorted((UT / "fts").glob(f"{n}_20*.parquet"))]).drop(columns=["items"]).drop_duplicates("an"); q = first8k(q, K8); q = q[DRUG[q.j.values]]; q["er"] = q["items"].fillna("").str.contains("2.02", regex=False); q = q.sort_values(["j", "k", "et"]).drop_duplicates(["j", "k"]); print(n, len(q)); q["since"] = q.k - q.groupby("j").k.shift(1); q = q[~q.er]
    e = study(q[["j", "k", "sess", "since", "m", "an", "et"]]); e.to_parquet(W / f"e_{n}.parquet"); e = e[(e.p >= 1) & (e.mc >= 2e7)]; sm = e[(e.mc < 2e9)]
    line(sm, f"{n} <2bn all"); f = sm[~(sm.since <= 63)]; line(f, f"{n} first in 63")
    for lo, hi in ((-9, -.3), (-.3, -.1), (-.1, .03), (.03, .15), (.15, 9)): line(f[(f.gap > lo) & (f.gap <= hi)], f"   gap {lo} to {hi}")
    for lo, hi in ((2e7, 3e8), (3e8, 2e9), (2e9, 1e13)): z = e[(e.mc >= lo) & (e.mc < hi) & ~(e.since <= 63)]; line(z, f"   cap {lo/1e6:.0f}-{hi/1e6:.0f}m")
