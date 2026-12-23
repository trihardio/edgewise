"""Point-in-time macro surprises (actual against consensus) by country and kind, from the LSE calendar."""
import re, numpy as np, pandas as pd, net
CUR = dict(US="USD", EA="EUR", EU="EUR", GB="GBP", UK="GBP", JP="JPY", AU="AUD", CA="CAD", CN="CNY", BR="BRL", ID="IDR", IN="INR", KR="KRW", MX="MXN", TR="TRY", ZA="ZAR", DE="EUR", FR="EUR", IT="EUR", CH="CHF", NZ="NZD", SE="SEK", NO="NOK", PL="PLN", HU="HUF", CZ="CZK", CL="CLP", CO="COP", TH="THB", PH="PHP", MY="MYR", SG="SGD", IL="ILS")
KIND = [("rate", r"interest rate decision|rate decision|lending facility|repo rate|selic|loan prime rate|cash reserve", 1), ("infl", r"inflation|cpi|ppi|price index|wage|earnings|producer price|core pce|wpi|import prices", 1),
        ("jobs", r"unemployment|jobless|claims|unemployed|claimant", -1), ("jobs", r"payroll|employment change|adp|jolts|job openings|full time|part time|participation", 1),
        ("trade", r"balance of trade|current account|goods trade balance|trade balance|exports", 1), ("trade", r"^imports", -1),
        ("growth", r"gdp|pmi|retail|industrial prod|manufacturing prod|factory orders|durable|confidence|sentiment|ism |business climate|tankan|machinery orders|construction output|building permits|housing starts|home sales|services|empire|philadelphia|philly|household spending|leading|activity|zew|ifo|mining|car sales|vehicle|loan growth|infrastructure|capacity", 1)]
MULT = dict(K=1e3, M=1e6, B=1e9, T=1e12)
def num(s):
    if s is None or s != s: return np.nan
    m = re.search(r"(-?)\s*[^\d\-.]{0,4}\s*(-?)(\d[\d,]*\.?\d*|\.\d+)\s*([KMBT]?)", str(s).replace(" ", ""))
    if not m: return np.nan
    v = float(m[3].replace(",", "")) * MULT.get(m[4], 1); return -v if (m[1] or m[2]) else v
def events():
    d = pd.read_parquet(net.D / "lse" / "calendar.parquet", columns=["datetime", "date", "region_code", "event", "period_hint", "actual", "previous", "consensus", "forecast"])
    d["name"] = d.event.str.replace(r"\s(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|Q\d)\b.*", "", regex=True).str.strip()
    for c in ("actual", "previous", "consensus", "forecast"): d[c[0]] = d[c].map(num)
    d["reg"] = d.region_code.replace(dict(EU="EA", UK="GB")); d["t"] = pd.to_datetime(d.datetime, utc=True).dt.tz_localize(None); d = d.sort_values("t", kind="stable").drop_duplicates(["reg", "event", "date"])
    import fixunits; d = fixunits.fix(d); lo = d.name.str.lower(); d["kind"] = None; d["sg"] = 0
    for k, rx, s in KIND:
        w = d.kind.isna() & lo.str.contains(rx, regex=True); d.loc[w, "kind"] = k; d.loc[w, "sg"] = s
    for ref, col in (("c", "s"), ("f", "sf"), ("p", "sp")):
        e = d["a"] - d[ref]; g = e.groupby([d.reg, d.name]); sd = g.transform(lambda x: np.sqrt((x ** 2).expanding(8).mean()).shift(1)); d[col] = (e / sd.where(sd > 0)).clip(-3, 3) * d.sg
    return d
if __name__ == "__main__":
    d = events(); x = d[d.s.notna() & d.kind.notna()]
    print(len(d), len(x), x.kind.value_counts().to_dict()); print(x.reg.value_counts().head(24).to_dict()); print(x.groupby(x.t.dt.year).size().to_dict())
    print("unlabelled", d[d.kind.isna() & d.c.notna()].name.value_counts().head(25).to_dict()); print("surprise mean by kind", x.groupby("kind").s.agg(["mean", "std"]).round(2).to_dict("index"))
    d.drop(columns=["datetime"]).to_parquet(net.D / "events.parquet")
