"""N2 overlap with Crypto Listing Decay Short: share of N2 events whose coin was 10..24 days past its first Binance spot daily bar
(listing_age on the signal day) with a down day (close < prior close) on at least one signal day from the release day to 3 days after."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L

E = pd.read_parquet(L.OUT / "events.parquet")
E = E[E.kind.isin(["UPBIT_KRW", "LIST_SPOT"]) & E.has_perp_at_event & E.split.isin(["train", "valid"])]
rows = []
for _, e in E.iterrows():
    base = e.perp[:-4]
    for cand in (e.ticker, base):
        d = L._read(L.CACHE / "spot_1d" / f"{cand}USDT.parquet")
        if d is not None:
            break
    if d is None:
        rows.append((e.kind, e.split, e.ticker, None, None)); continue
    first = d.index[0]
    day0 = e.t_known.normalize()
    hit, age0 = False, (day0 - first).days
    for k in range(0, 4):
        D = day0 + pd.Timedelta(days=k)
        if D in d.index and (D - pd.Timedelta(days=1)) in d.index:
            age = (D - first).days
            if 10 <= age <= 24 and d.loc[D, "close"] < d.loc[D - pd.Timedelta(days=1), "close"]:
                hit = True
    rows.append((e.kind, e.split, e.ticker, age0, hit))
R = pd.DataFrame(rows, columns=["kind", "split", "ticker", "age_days", "lds_possible"])
R.to_csv(L.OUT / "overlap_lds.csv", index=False)
g = R.groupby(["kind", "split"]).agg(events=("ticker", "size"), spot_found=("age_days", lambda x: x.notna().sum()),
                                      age_10_24=("age_days", lambda x: ((x >= 10) & (x <= 24)).sum()), lds_possible=("lds_possible", lambda x: (x == True).sum()))
print(g.to_string())
print("median age days (Upbit):", R[R.kind == "UPBIT_KRW"]["age_days"].median())
