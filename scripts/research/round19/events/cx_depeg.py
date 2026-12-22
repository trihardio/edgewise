"""Depeg catcher: standing limit bids far under fair value on pegged coins, Binance spot 1h bars (archive). Fair = $1, or the 48-hour median ratio to the underlying."""
import io, pathlib, zipfile, concurrent.futures as cf, numpy as np, pandas as pd, requests
H = pathlib.Path(__file__).parent; F = H / "data/peg"; F.mkdir(exist_ok=True); s = requests.Session()
ST = ["USDCUSDT", "BUSDUSDT", "TUSDUSDT", "USDPUSDT", "PAXUSDT", "SUSDUSDT", "USTUSDT", "USDSUSDT", "USDSBUSDT", "DAIUSDT", "FDUSDUSDT", "USDEUSDT", "XUSDUSDT", "USD1USDT", "BFUSDUSDT", "RLUSDUSDT", "UUSDT", "USDSBUSDS", "EURIUSDT", "AEURUSDT", "FDUSDUSDC", "USDCBUSD", "USDPBUSD", "TUSDBUSD", "TUSDBTC"]
RT = ["WBTCBTC", "WBETHETH", "BNSOLSOL", "BETHETH", "WBETHUSDT", "BNSOLUSDT", "WBTCUSDT", "BETHUSDT", "PAXGUSDT", "ETHUSDT", "SOLUSDT", "BTCUSDT", "EURUSDT"]
def get(a):
    sym, ym = a
    try:
        r = s.get(f"https://data.binance.vision/data/spot/monthly/klines/{sym}/1h/{sym}-1h-{ym}.zip", timeout=30)
        if r.status_code != 200: return None
        z = zipfile.ZipFile(io.BytesIO(r.content)); b = pd.read_csv(z.open(z.namelist()[0]), header=None).iloc[:, [0, 1, 2, 3, 4, 7]]; b.columns = ["t", "o", "h", "l", "c", "qv"]; b["t"] = pd.to_datetime(np.where(b.t > 1e14, b.t // 1000, b.t), unit="ms"); return b
    except Exception: return None
def load(sym):
    f = F / f"{sym}.parquet"
    if f.exists(): return pd.read_parquet(f)
    with cf.ThreadPoolExecutor(8) as ex: p = [b for b in ex.map(get, [(sym, str(m)) for m in pd.period_range("2019-01", "2026-11", freq="M")]) if b is not None]
    if not p: return None
    b = pd.concat(p).drop_duplicates("t").set_index("t").sort_index(); b.to_parquet(f); return b
if __name__ == "__main__":
    B = {k: load(k) for k in ST + RT}; B = {k: v for k, v in B.items() if v is not None}; print({k: (str(v.index[0])[:7], str(v.index[-1])[:7]) for k, v in B.items()})
    rows = []
    for k, b in B.items():
        if k in ("ETHUSDT", "SOLUSDT", "BTCUSDT", "EURUSDT", "PAXGUSDT", "TUSDBTC"): continue
        if k in ("WBETHUSDT", "BETHUSDT"): u = B["ETHUSDT"].c
        elif k == "BNSOLUSDT": u = B["SOLUSDT"].c
        elif k == "WBTCUSDT": u = B["BTCUSDT"].c
        elif k in ("EURIUSDT", "AEURUSDT"): u = B["EURUSDT"].c
        else: u = None
        if k in RT or k in ("EURIUSDT", "AEURUSDT"): c = b.c / u.reindex(b.index) if u is not None else b.c; fair = c.rolling(48, min_periods=24).median().shift(1) * (u.reindex(b.index).shift(1) if u is not None else 1)
        else: fair = pd.Series(1.0, index=b.index)
        for lv in (.02, .03, .05, .08, .12, .2):
            i, n = 48, len(b); l, h, o, cl, fr, qv = b.l.values, b.h.values, b.o.values, b.c.values, fair.values, b.qv.values
            while i < n:
                bid = fr[i] * (1 - lv)
                if l[i] < bid * .999 and qv[i] > 0:
                    px = min(bid, o[i]) if o[i] < bid else bid; e = i + 1
                    while e < n and h[e] < (fr[e] if u is not None else 1) * .995 and e - i < 24 * 30: e += 1     # sell limit 0.5% under fair, 30 days at most
                    e = min(e, n - 1)                                  # never recovered before the pair ended: sold at its last price
                    out = max(o[e], (fr[e] if u is not None else 1) * .995) if h[e] >= (fr[e] if u is not None else 1) * .995 else cl[e]
                    rows.append((k, lv, b.index[i], e - i, out / px * .999 ** 2 - 1, qv[i])); i = e + 1
                else: i += 1
    t = pd.DataFrame(rows, columns=["sym", "lv", "t", "hours", "ret", "qv"]); t.to_csv(H / "out/depeg.csv", index=False)
    print(t.groupby("lv").ret.agg(["count", "mean", "median", "min", "max"]).round(3).to_csv(sep=" ")); print(t[t.lv == .05].assign(t=t.t.astype(str).str[:13], ret=t.ret.round(3), qv=t.qv.round()).drop(columns="lv").to_csv(index=False, sep=" "))
