"""What an order really costs on OKX: half spread plus walking the book, now, for every coin in the study; and the dollars traded in the hour the replayed trades filled."""
import json, numpy as np, pandas as pd, dl, eng as E, rev_check as C
def walk(side, usd, mult=1.0):
    left, paid, got = usd, 0.0, 0.0
    for p, q, *_ in side:
        p, q = float(p), float(q) * mult; x = min(left, p * q); got += x / p; left -= x
        if left <= 0: return usd / got
    return np.nan
if __name__ == "__main__":
    ct = {x["instId"]: float(x["ctVal"]) for x in dl.js("https://www.okx.com/api/v5/public/instruments?instType=SWAP")["data"] if x["ctVal"]}; r = []
    for f in sorted((E.D / "borrow").glob("*.parquet")):
        for i in (f"{f.stem}-USDT", f"{f.stem}-USDT-SWAP"):
            z = (dl.js(f"https://www.okx.com/api/v5/market/books?instId={i}&sz=200") or {}).get("data")
            if not z: continue
            a, b = z[0]["asks"], z[0]["bids"]; mid = (float(a[0][0]) + float(b[0][0])) / 2; m = ct.get(i, 1.0)
            r.append(dict(coin=f.stem, leg="perp" if i.endswith("SWAP") else "spot", **{f"${u}": ((walk(a, u, m) / mid - 1) + (1 - walk(b, u, m) / mid)) / 2 * 1e4 for u in (500, 2000, 5000, 15000, 30000)}))
    d = pd.DataFrame(r); d.to_parquet(E.D / "okx_books.parquet"); print("cost of one side, bps, no fee: median\n", d.groupby("leg").median(numeric_only=True).round(1).to_string(), "\nworst quarter\n", d.groupby("leg").quantile(.75, numeric_only=True).round(1).to_string())
    t = pd.read_parquet(E.D / "rev_trades_open.parquet"); v = {}
    for leg, s in (("spot", "-USDT"), ("perp", "-USDT-SWAP")):
        x = []
        for _, q in t.iterrows():
            pg = {int(k[0]): float(k[7] or 0) for k in C.page("px", q.coin + s, q.a)}; x.append(pg.get(C.ms(q.a + C.H), np.nan))
        print(leg, "dollars traded in the entry hour, quantiles 10/25/50", np.nanquantile(x, [.1, .25, .5]).round().tolist())
    k = d[d.coin.isin(t.coin)].groupby("leg").median(numeric_only=True).round(1); print("coins actually traded\n", k.to_string())
