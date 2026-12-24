"""Real order-book depth (Binance bookDepth archive) at the entry and exit hours of both claims: 45 random name-weekends of claim 2."""
import io, sys, zipfile
from panel import *
sys.path.insert(0, str(ROOT/"round20")); from net import get
CA = OUT/"bookdepth"; CA.mkdir(exist_ok=True)
def day(s, d):
    f = CA/f"{s}-{d:%Y-%m-%d}.parquet"
    if f.exists(): return pd.read_parquet(f)
    z = zipfile.ZipFile(io.BytesIO(get(f"https://data.binance.vision/data/futures/um/daily/bookDepth/{s}/{s}-bookDepth-{d:%Y-%m-%d}.zip")))
    x = pd.read_csv(z.open(z.namelist()[0])); x["timestamp"] = pd.to_datetime(x.timestamp, utc=True); x = x[x.percentage.abs() <= 1]; x.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").replace(f); return x
def impact(X, a, b):
    """Mean distance from the middle price, in %, of an order of X dollars; depth spread evenly inside 0-0.2% and 0.2-1%."""
    if not a > 0: a = 1.
    if X <= a: return .1*X/a
    y = min(1., (X-a)/max(b-a, 1.)); return (a*.1+(X-a)*(.2+.4*y))/X
if __name__ == "__main__":
    t = pd.read_parquet(OUT/"c2_trades.parquet"); t = t[t.brk >= "2026-06-01"]; t = t.sample(45, random_state=7); rows, miss = [], []
    for x in t.itertuples():
        try: S = pd.concat([day(x.sym, x.brk-pd.Timedelta(days=1)), day(x.sym, x.brk)])
        except Exception as e: miss.append((x.sym, str(x.brk)[:10], str(e)[:40])); continue
        for h, buy in ((-4, x.side > 0), (-1, x.side < 0), (1, x.side < 0), (2, x.side < 0), (3, x.side < 0), (4, x.side < 0), (9, x.side < 0), (14, x.side < 0)):
            c = pd.Timestamp(x.brk, tz="UTC")+pd.Timedelta(hours=h); w = S[(S.timestamp >= c) & (S.timestamp <= c+pd.Timedelta(minutes=5)) & (np.sign(S.percentage) == (1 if buy else -1))]
            a, b = (w[w.percentage.abs() == p].notional.median() for p in (.2, 1)); rows.append((x.sym, x.brk, x.w, x.dv, h, a, b, impact(1e4, a, b), impact(1e5*x.w, a, b), impact(3333, a, b)))
    r = pd.DataFrame(rows, columns="sym brk w dv h d02 d1 imp10k impw imp3k".split()); r.to_parquet(OUT/"c5_depth.parquet"); print("name-weekends", r.groupby(["sym", "brk"]).ngroups, "missing", len(miss), miss[:4])
    for h, g in r.groupby("h"): g = g[g.d1.notna()]; print(f"hour {h:+d} of Monday n{len(g)} no0.2band {int(g.d02.isna().sum())} | $ within 0.2%: q25 {g.d02.quantile(.25):.0f} med {g.d02.median():.0f} | within 1% med {g.d1.median():.0f} | cost % beyond fee: $10k mean {g.imp10k.mean():.3f} med {g.imp10k.median():.3f}; claim-2 size mean {g.impw.mean():.3f}; $3.3k mean {g.imp3k.mean():.3f}")
