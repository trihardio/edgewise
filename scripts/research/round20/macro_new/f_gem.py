"""World Bank Global Economic Monitor, monthly: goods exports and imports, reserves, output, per country (free API, source 15). Today's figures, not first prints."""
import json, net, pandas as pd
I = dict(x="DXGSRMRCHSACD", m="DMGSRMRCHSACD", res="TOTRESV", ip="IPTOTSAKD", gdp="NYGDPMKTPSACD"); o = {}
for k, i in I.items():
    for r in json.load(open(net.RAW / "gem" / f"{i}.json"))[1]:
        if r["value"] is not None and "M" in r["date"]: o[(k, r["country"]["id"], pd.Period(r["date"].replace("M", "-"), "M").to_timestamp("M").normalize())] = float(r["value"])
s = pd.Series(o); s.index.names = ["item", "c", "m"]; d = s.unstack("c").sort_index(); d.columns = list(d.columns); d.to_parquet(net.D / "gem.parquet")
for k in sorted(set(d.index.get_level_values(0))): q = d.loc[k]; print(k, len(q), "first", {c: str(q[c].first_valid_index())[:4] for c in q}, "last", {str(q[c].last_valid_index())[:7] for c in q})
