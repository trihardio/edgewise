"""How fast the move comes: Binance perp 1-minute bars around each Upbit notice (round 10 minutes.py method).

Source: data.binance.vision futures/um/daily/klines/<SYM>/1m (shared plain client). Saved to
data/cache/round11_korean_notices/perp_1m/<SYM>-<date>.parquet. Per event: close-to-close move from the last
minute before the notice minute to +1, +3, +5, +15, +60 min and to the planned E0 entry open; highest high in the
first 60 min; quote volume in the notice minute vs the 60 min before (a real notice shows a jump in its own
minute: the timestamp and time-zone check). Usage: minutes.py [holdout] (holdout only after the look).
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import knlib as L  # noqa: E402
import run_design as D  # noqa: E402

sys.path.insert(0, str(HERE.parents[2]))
import crypto_pit_data as pit  # noqa: E402

C1M = L.DL / "perp_1m"


def day_1m(sym: str, d: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame | None:
    f = C1M / f"{sym}-{d:%Y-%m-%d}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    raw = pit._get(f"{pit.CDN}/data/futures/um/daily/klines/{sym}/1m/{sym}-1m-{d:%Y-%m-%d}.zip")
    if raw is None:
        return None
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0]).decode()
    rows = [x.split(",")[:8] for x in txt.splitlines() if x and x[0].isdigit()]
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume", "ct", "quote_volume"]).apply(pd.to_numeric)
    t = df["t"].astype("int64")
    df.index = pd.to_datetime(np.where(t > 10**14, t // 1000, t), unit="ms", utc=True)
    df = df[["open", "high", "low", "close", "quote_volume"]]
    assert df.index.max() < end
    C1M.mkdir(parents=True, exist_ok=True)
    df.to_parquet(f)
    return df


def main():
    holdout = len(sys.argv) > 1 and sys.argv[1] == "holdout"
    end = L.BAR_END_ALL if holdout else L.BAR_END_DESIGN
    ev = D.load_events(holdout).drop_duplicates(["perp", "t"])
    rows = []
    for _, r in ev.iterrows():
        days = sorted({(r.t + pd.Timedelta(minutes=m)).floor("D") for m in (-70, 0, 70)})
        parts = [p for d in days if (p := day_1m(r.perp, d, end)) is not None]
        if not parts:
            rows.append(dict(perp=r.perp, t=r.t, type=r.type, ok=False)); continue
        m = pd.concat(parts).sort_index()
        m = m[~m.index.duplicated()]
        t0 = r.t.floor("min")
        pre = m[m.index < t0]
        if pre.empty:
            rows.append(dict(perp=r.perp, t=r.t, type=r.type, ok=False)); continue
        p0 = pre.close.iloc[-1]
        out = dict(perp=r.perp, t=r.t, type=r.type, ok=True)
        for k in (1, 3, 5, 15, 60):
            w = m[m.index <= t0 + pd.Timedelta(minutes=k - 1)]
            out[f"m{k}"] = 100 * (w.close.iloc[-1] / p0 - 1)
        first = m[(m.index >= t0) & (m.index < t0 + pd.Timedelta(minutes=60))]
        out["high60"] = 100 * (first.high.max() / p0 - 1)
        e = m[m.index == L.entry_hour(r.t)]
        out["to_entry"] = 100 * (e.open.iloc[0] / p0 - 1) if len(e) else np.nan
        base = m[(m.index >= t0 - pd.Timedelta(minutes=60)) & (m.index < t0)].quote_volume.mean()
        out["vol_jump"] = float(m.loc[m.index == t0, "quote_volume"].sum() / base) if base > 0 else np.nan
        win = m[(m.index >= t0 - pd.Timedelta(minutes=30)) & (m.index <= t0 + pd.Timedelta(minutes=30))]
        out["minute_of_max_vol"] = int((win.quote_volume.idxmax() - t0) / pd.Timedelta(minutes=1)) if len(win) else np.nan
        rows.append(out)
    R = pd.DataFrame(rows)
    tag = "holdout" if holdout else "design"
    R.to_csv(L.OUT / f"{tag}_minutes.csv", index=False)
    ok = R[R.ok]
    summ = {}
    for ty, g in ok.groupby("type"):
        summ[ty] = dict(n=int(len(g)), median={c: round(float(g[c].median()), 2) for c in ("m1", "m3", "m5", "m15", "m60", "high60", "to_entry", "vol_jump")},
                        share_max_vol_within_2min=round(float((g.minute_of_max_vol.between(0, 2)).mean()), 2))
    (L.OUT / f"{tag}_minutes.json").write_text(json.dumps(dict(events=len(R), with_1m=len(ok), by_type=summ), indent=1))
    print(tag, "events", len(R), "with 1m", len(ok), json.dumps(summ)[:2500])


if __name__ == "__main__":
    main()
