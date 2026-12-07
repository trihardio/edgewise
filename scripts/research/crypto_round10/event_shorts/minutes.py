"""How fast the move comes: perp 1-minute bars around each design announcement (before 2025-01-01 only).

Source: data.binance.vision futures/um/daily/klines/<SYM>/1m (plain client, same helper as the shared cache).
Saved to data/cache/round10_event_shorts/perp_1m/<SYM>-<date>.parquet. For every tradable design event:
the close-to-close move from the last minute before the announcement (minute bar that closes at or before t) to
t+1, +5, +15, +60 min and to the planned 1h entry open; quote volume in the announcement minute vs the 60 min before
(a time check: a real announcement shows a volume jump in its own minute).
"""
import io, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parent))
import crypto_pit_data as pit
import lib

C1M = lib.ROOT / "data" / "cache" / "round10_event_shorts" / "perp_1m"
C1M.mkdir(parents=True, exist_ok=True)


def day_1m(sym, d):
    f = C1M / f"{sym}-{d:%Y-%m-%d}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    raw = pit._get(f"{pit.CDN}/data/futures/um/daily/klines/{sym}/1m/{sym}-1m-{d:%Y-%m-%d}.zip")
    if raw is None:
        return None
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0]).decode()
    rows = [l.split(",")[:8] for l in txt.splitlines() if l and l[0].isdigit()]
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume", "ct", "quote_volume"]).apply(pd.to_numeric)
    t = df["t"].astype("int64")
    df.index = pd.to_datetime(np.where(t > 10**14, t // 1000, t), unit="ms", utc=True)
    df = df[["open", "high", "low", "close", "quote_volume"]]
    assert df.index.max() < lib.BAR_END_DESIGN
    df.to_parquet(f)
    return df


def main():
    ev = pd.read_csv(lib.OUT / "events.csv", parse_dates=["t", "entry"])
    ev = ev[ev.tradable & (ev.t < lib.CUT)].drop_duplicates(["perp", "t"])
    assert (ev.t < lib.CUT).all()
    rows = []
    for _, r in ev.iterrows():
        days = sorted({r.t.floor("D"), (r.t + pd.Timedelta(minutes=70)).floor("D"), (r.t - pd.Timedelta(minutes=70)).floor("D")})
        parts = [p for d in days if (p := day_1m(r.perp, d)) is not None]
        if not parts:
            rows.append(dict(perp=r.perp, t=r.t, type=r.type, ok=False)); continue
        m = pd.concat(parts).sort_index()
        m = m[~m.index.duplicated()]
        t0 = r.t.floor("min")                       # minute that holds the announcement
        pre = m[m.index < t0]
        if pre.empty:
            rows.append(dict(perp=r.perp, t=r.t, type=r.type, ok=False)); continue
        p0 = pre.close.iloc[-1]
        out = dict(perp=r.perp, t=r.t, type=r.type, ok=True)
        for k in (1, 5, 15, 60):
            w = m[m.index <= t0 + pd.Timedelta(minutes=k - 1)]
            out[f"m{k}"] = 100 * (w.close.iloc[-1] / p0 - 1)
            out[f"low{k}"] = 100 * (m[(m.index >= t0) & (m.index <= t0 + pd.Timedelta(minutes=k - 1))].low.min() / p0 - 1)
        e = m[m.index == r.entry]
        out["to_entry"] = 100 * (e.open.iloc[0] / p0 - 1) if len(e) else np.nan
        base = m[(m.index >= t0 - pd.Timedelta(minutes=60)) & (m.index < t0)].quote_volume.mean()
        out["vol_jump"] = float(m.loc[m.index == t0, "quote_volume"].sum() / base) if base > 0 else np.nan
        out["minute_of_max_vol"] = int((m[(m.index >= t0 - pd.Timedelta(minutes=30)) & (m.index <= t0 + pd.Timedelta(minutes=30))]
                                        .quote_volume.idxmax() - t0) / pd.Timedelta(minutes=1))
        rows.append(out)
    R = pd.DataFrame(rows)
    R.to_csv(lib.OUT / "design_minutes.csv", index=False)
    ok = R[R.ok]
    print("events", len(R), "with 1m data", len(ok))
    q = ok[["m1", "m5", "m15", "m60", "to_entry", "low60", "vol_jump"]].describe(percentiles=[.1, .25, .5, .75, .9]).round(2)
    print(q.to_string())
    print("max-volume minute vs announcement minute (0 = same):", ok.minute_of_max_vol.value_counts().head(6).to_dict())


if __name__ == "__main__":
    main()
