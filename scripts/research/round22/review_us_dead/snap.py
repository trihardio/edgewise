"""Old public snapshots of US daily prices -> data/snap_<name>.parquet (s = letters of the ticker, d, o, h, l, c adjusted, v, r = close as it stood in the file), only tickers that an SEC-priced issuer ever used.
Run with python -I (the zips are downloaded data; nothing is unpacked to disk). usage: snap.py hsmd|sm2020|sm2022|wiki"""
import io, re, sys, zipfile, numpy as np, pandas as pd, duckdb; from pathlib import Path
H = Path(__file__).resolve().parent; F = H.parents[1] / "round19/us_factory/data"; W = H / "data"; which = sys.argv[1]
z = np.load(F / "meta.npz"); sec = set(z["ciks"][z["SRC"] == 0].astype(str)); t = pd.read_parquet(F / "tk.parquet"); L = lambda s: re.sub("[^A-Z]", "", str(s).upper()); want = {L(x) for x, k in zip(t.tk, t.cik) if str(k) in sec} - {""}
Z = zipfile.ZipFile(W / "ext" / which / "x.zip"); out = []; bad = 0
if which == "wiki":
    n = [x for x in Z.namelist() if x.lower().endswith(".csv")]; print(n)
    for ch in pd.read_csv(Z.open(n[0]), chunksize=1_000_000, usecols=["ticker", "date", "open", "high", "low", "close", "volume", "adj_open", "adj_high", "adj_low", "adj_close"]):
        ch = ch[(ch.date >= "2009-12-01")]; ch["s"] = ch.ticker.map(L); ch = ch[ch.s.isin(want)]
        out.append(pd.DataFrame({"s": ch.s, "d": ch.date, "o": ch.adj_open, "h": ch.adj_high, "l": ch.adj_low, "c": ch.adj_close, "v": ch.volume, "r": ch.close}))
else:
    pat = {"hsmd": r"^Data/Stocks/(.+)\.us\.txt$", "sm2020": r"^stocks/(.+)\.csv$", "sm2022": r"^stock_market_data/[^/]+/csv/(.+)\.csv$"}[which]; seen = set()
    for n in Z.namelist():
        m = re.match(pat, n)
        if not m or L(m[1]) not in want or L(m[1]) in seen: continue
        try: x = pd.read_csv(io.BytesIO(Z.read(n)))
        except Exception: bad += 1; continue
        if not len(x): bad += 1; continue
        seen.add(L(m[1])); x.columns = [c.lower() for c in x.columns]; d = pd.to_datetime(x.date, format="%d-%m-%Y" if which == "sm2022" else "%Y-%m-%d", errors="coerce"); adj = x.get("adj close", x.get("adjusted close", x["close"])); k = adj / x["close"]
        q = pd.DataFrame({"s": L(m[1]), "d": d, "o": x.open * k, "h": x.high * k, "l": x.low * k, "c": adj, "v": x.volume, "r": x["close"]}); out.append(q[(q.d >= "2009-12-01")])
q = pd.concat(out); q["d"] = pd.to_datetime(q.d); q = q[(q.c > 0) & q.d.notna()].sort_values(["s", "d"]).drop_duplicates(["s", "d"]); q.astype({k: "f4" for k in "ohlcr"} | {"v": "f8"}).to_parquet(W / f"snap_{which}.parquet")
g = q.groupby("s").d.agg(["min", "max", "size"]); print(which, "wanted", len(want), "found", len(g), "rows", len(q), "unreadable", bad, "| last day by year", g["max"].dt.year.value_counts().sort_index().to_dict(), "| no volume", (q.v <= 0).mean().round(3), "open missing", (~(q.o > 0)).mean().round(3))
