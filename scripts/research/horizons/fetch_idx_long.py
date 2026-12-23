"""Yahoo's full daily close and volume for the Jakarta stocks listed today (survivors only): the 1- and 3-year ranges."""
import numpy as np
import pandas as pd
from common import ROOT

from lemma.brief import data as bd

OUT = ROOT / "data/cache/horizons/idx_long.parquet"
if __name__ == "__main__":
    got = bd._download([f"{u['ticker']}.JK" for u in bd.universe()], "max")
    fr = [d[["close", "volume"]].astype(np.float32).assign(code=s.removesuffix(".JK"), date=pd.DatetimeIndex(d.index).tz_localize(None))
          for s, d in got.items()]
    t = pd.concat(fr, ignore_index=True).dropna(subset=["close"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    t.to_parquet(OUT, index=False)
    print(len(got), "stocks", len(t), "rows", t.date.min(), t.date.max())
