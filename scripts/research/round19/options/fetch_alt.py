"""Same tape for the USDC-settled SOL and XRP options (2024-2026): markets no earlier round read. Prices are in USDC per coin."""
import sys, pandas as pd, fetch_tape as f
from series import F, H
from concurrent.futures import ThreadPoolExecutor
def main(a, rate):
    f.RATE = rate; u = f"{a}_USDC"
    if not (H / f"data/perp_{a}.parquet").exists():
        F.END = pd.Timestamp.now("UTC").floor("h"); F.START = pd.Timestamp("2022-06-01", tz="UTC")
        o = {"delivery": F.delivery(f"{a.lower()}_usdc"), "perp": F.perp_hourly(f"{u}-PERPETUAL")}
        r, t = {}, F.START
        while t < F.END:
            v = min(t + pd.Timedelta(days=30), F.END); r |= {int(x["timestamp"]): float(x["interest_8h"]) for x in F.get_json(F.DERIBIT, "get_funding_rate_history", {"instrument_name": f"{u}-PERPETUAL", "start_timestamp": int(t.timestamp()*1000), "end_timestamp": int(v.timestamp()*1000)})}; t = v
        s = pd.Series(r, dtype=float); s.index = pd.to_datetime(s.index, unit="ms", utc=True); o["fund8h"] = s
        for k, s in o.items(): s.rename(k).to_frame().to_parquet(H / f"data/{k}_{a}.parquet"); print(a, k, len(s), s.index[0], s.index[-1], flush=True)
    I = pd.read_parquet(H / "data/i_USDC.parquet"); I = I[(I.u == u) & (I.exp.dt.day_of_week == 4) & (I.exp < pd.Timestamp.now("UTC"))]; px = pd.read_parquet(H / f"data/perp_{a}.parquet").iloc[:, 0]
    for exp, g in sorted(I.groupby("exp"), reverse=True):
        p = f.T / f"{a}_{exp.date()}.parquet"
        if p.exists(): continue
        s = px[exp - pd.Timedelta(days=40):exp]
        if len(s): g = g[(g.strike > s.min() * .7) & (g.strike < s.max() * 1.35)]
        jobs = [(r.instrument_name, int(max(r.cre, exp - pd.Timedelta(days=45)).timestamp() * 1000), int(exp.timestamp() * 1000)) for r in g.itertuples()]
        with ThreadPoolExecutor(12) as ex: out = [x for x in ex.map(lambda j: f.bars(*j), jobs) if x is not None]
        if out: pd.concat(out).to_parquet(p)
        print(p.stem, len(jobs), sum(map(len, out)), flush=True)
if __name__ == "__main__": main(sys.argv[1], 14)
