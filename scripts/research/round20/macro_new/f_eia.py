"""EIA weekly petroleum (DBnomics mirror: eia.gov refuses scripts) and the weekly gas storage history (ir.eia.gov)."""
import json, net, io, pandas as pd
S = dict(crude="WCESTUS1.W", gasoline="WGTSTUS1.W", distillate="WDISTUS1.W", util="WPULEUS3.W", prod="WCRFPUS2.W", supplied="WRPUPUS2.W", gas_dem="WGFUPUS2.W", dist_dem="WDIUPUS2.W",
         cushing="W_EPC0_SAX_YCUOK_MBBL.W", imports="WCRIMUS2.W", exports="WCREXUS2.W", total="WTTSTUS1.W", jet="WKJSTUS1.W", propane="WPRSTUS1.W", spr="WCSSTUS1.W", runs="WCRRIUS2.W")
o = {}
for k, s in S.items():
    try:
        j = json.loads(net.get(f"https://api.db.nomics.world/v22/series/EIA/PET/{s}?observations=1", f"eia_{k}.json"))["series"]["docs"][0]
        o[k] = pd.Series(pd.to_numeric(pd.Series(j["value"]), errors="coerce").to_numpy(), pd.to_datetime(j["period_start_day"]))
    except Exception as e: print(k, repr(e)[:100])
d = pd.DataFrame(o).sort_index(); d.to_parquet(net.D / "eia_pet.parquet")
print(d.apply(lambda x: pd.Series([x.first_valid_index(), x.last_valid_index(), x.count(), x.iloc[-1]])).T.to_string()); print(d.index[-3:], d.index.dayofweek.value_counts().to_dict())
x = pd.read_excel(io.BytesIO(net.get("https://ir.eia.gov/ngs/ngshistory.xls", "ngs.xls")), header=None); print(x.iloc[4:10].to_string()[:900]); print(x.tail(2).to_string()[:400])
