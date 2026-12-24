"""How far does the price of a Venue Fade short move in the first minutes after 00:00 UTC?  1-minute bars of every event since 2022."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
import env, time
from veto import *
F = all_events(); F["t"] = T0[F.i]; F = F[F.t >= "2022"]; F.to_parquet(D / "events.parquet")
end, rows = time.time() + float(sys.argv[1]), []
for r in F.itertuples():
    if time.time() > end: print("time is up"); break
    a = int(r.t.timestamp() * 1000) if r.t.tz else int(r.t.tz_localize("UTC").timestamp() * 1000)
    try: k = env.get("https://fapi.binance.com/fapi/v1/klines", symbol=r.sym if r.sym.isascii() else r.sym, interval="1m", startTime=a, limit=61)
    except Exception as e: continue
    if len(k) < 61 or k[0][0] != a: continue
    o = [float(x[1]) for x in k]; rows.append([r.t, r.ven, r.sym, r.f24, r.jump, *[o[m] / o[0] - 1 for m in (1, 3, 5, 6, 10, 15, 30, 60)]])
d = pd.DataFrame(rows, columns=["t", "ven", "sym", "f24", "jump", "m1", "m3", "m5", "m6", "m10", "m15", "m30", "m60"]); d.to_parquet(D / "fills.parquet")
c = ["m1", "m3", "m5", "m6", "m10", "m15", "m30", "m60"]; print(len(d), "events of", len(F))
print((100 * d[c]).agg(["mean", "median", "std"]).round(3).to_string()); print("t", (d[c].mean() / d[c].std() * len(d) ** .5).round(2).to_dict())
g = d.groupby(d.t.dt.year)[c].mean().mul(100).round(2); print(g.to_string())
