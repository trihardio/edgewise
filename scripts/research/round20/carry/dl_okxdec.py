"""OKX funding from 25 November 2026 on for the lent coins (the bulk files end on 30 November). One small page at a time -> data/okx_dec/<coin>.parquet"""
import pandas as pd, dl, eng as E
t0 = int(pd.Timestamp("2026-11-25", tz="UTC").timestamp() * 1000)
out = E.D / "okx_dec"; out.mkdir(exist_ok=True)
for f in sorted((E.D / "borrow").glob("*.parquet")):
    c, g, r, a = f.stem, out / f.name, [], ""
    if g.exists():
        continue
    while True:
        z = (dl.js(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={c}-USDT-SWAP&limit=100{a}") or {}).get("data", [])
        r += [(int(x["fundingTime"]), float(x["realizedRate"] or x["fundingRate"])) for x in z]
        if len(z) < 100 or r[-1][0] < t0:
            break
        a = f"&after={r[-1][0]}"
    d = pd.DataFrame(r, columns=["t", "r"]).query("t >= @t0").sort_values("t")
    d.to_parquet(g)
    print(c, len(d), flush=True)
