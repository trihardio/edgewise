"""Raw data checks: archive v files fetched again from Binance; today's quoted spread on the exact structures; option marks that jump."""
import json, sys, zipfile, io
from book import *
from state import panel
DL = Path(sys.argv[1]); c, q = panel("perp")
for z in sorted(DL.glob("*.zip")):
    s = z.name.split("-")[0]; b = zipfile.ZipFile(z); d = pd.read_csv(io.BytesIO(b.read(b.namelist()[0])), header=None); d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float); ix = pd.to_datetime(d[0].astype("int64"), unit="ms", utc=True).dt.as_unit("ns").values
    a = c[s].reindex(pd.DatetimeIndex(ix, tz="UTC")).values; v = q[s].reindex(pd.DatetimeIndex(ix, tz="UTC")).values; print(z.stem, len(d), "bars, largest close gap %", round(100 * np.nanmax(np.abs(a / d[4].values - 1)), 4), "missing", int(np.isnan(a).sum()), "largest volume gap %", round(100 * np.nanmax(np.abs(v / d[7].values - 1)), 3))
r = c.pct_change(fill_method=None); print("flat days by year", (r == 0).sum(axis=1).groupby(r.index.year).sum().to_dict(), "| moves over 100% a day", (r.abs() > 1).sum(axis=1).groupby(r.index.year).sum().to_dict())
now = pd.Timestamp.now("UTC")
for cn in ("BTC", "ETH"):
    J = json.load(open(DL / f"book_{cn}.json"))["result"]; rows = []
    for x in J:
        n = x["instrument_name"].split("-"); e = pd.to_datetime(n[1], format="%d%b%y", utc=True) + pd.Timedelta(hours=8); T = (e - now).total_seconds() / 86400
        if n[0] == cn and 3.5 < T < 11 and e.dayofweek == 4: rows.append((e, float(n[2]), 1 if n[3] == "C" else -1, x["bid_price"], x["ask_price"], x["mark_price"], x["mark_iv"], x["underlying_price"], T))
    g = pd.DataFrame(rows, columns="e K cp bid ask mark iv S T".split()); from scipy.special import ndtr
    v = g.iv / 100 * np.sqrt(g["T"] / 365); g["ad"] = ndtr(g.cp * (np.log(g.S / g.K) / v + v / 2)); g["half"] = (g.ask - g.bid) / 2 * 1e4; print(cn, "expiry", g.e.iloc[0].date(), "days", round(g["T"].iloc[0], 1), {n: (round(k.half.median(), 1), "bid gap to mark", round(((k.mark - k.bid) * 1e4).median(), 1), len(k)) for n, k in g.dropna().groupby(pd.cut(g.ad, [.05, .15, .25, .35, .45, .55]), observed=True)})
