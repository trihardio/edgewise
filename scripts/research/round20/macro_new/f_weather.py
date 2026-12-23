"""Daily weather (ERA5 through Open-Meteo, 1990 on) at growing regions. ERA5 arrives about five days late: the tests lag it by six days."""
import json, net, pandas as pd, sys
P = dict(cof_sulminas=(-21.5, -45.5), cof_cerrado=(-18.9, -47.0), cof_mogiana=(-20.5, -47.4), cof_vietnam=(12.7, 108.1), cof_espirito=(-19.2, -40.4),
         coc_soubre=(5.8, -6.6), coc_daloa=(6.9, -6.4), coc_ashanti=(6.7, -1.9), coc_western=(6.2, -2.6),
         palm_johor=(2.0, 103.3), palm_sabah=(5.4, 117.9), palm_riau=(0.6, 101.4), palm_kalteng=(-2.4, 112.6), palm_sumut=(2.6, 99.4),
         sug_ribeirao=(-21.2, -47.8), sug_maharashtra=(18.0, 75.0), sug_up=(28.0, 79.5), sug_khonkaen=(16.4, 102.8),
         soy_matogrosso=(-12.6, -55.7), soy_parana=(-24.5, -53.0), soy_pampas=(-33.9, -61.5), soy_rgs=(-28.3, -53.5),
         whe_kansas=(38.3, -98.6), whe_rostov=(46.9, 40.5), whe_beauce=(48.1, 1.5), whe_nsw=(-33.9, 147.9), whe_dakota=(47.5, -99.5), whe_ukraine=(47.8, 34.0),
         corn_iowa=(42.0, -93.6), corn_illinois=(40.0, -89.2), corn_nebraska=(41.0, -98.0), corn_indiana=(40.3, -86.5), corn_minnesota=(44.2, -94.8),
         cot_texas=(33.6, -101.8), cot_gujarat=(22.3, 71.0))
o = []
for k, (a, b) in P.items():
    u = f"https://archive-api.open-meteo.com/v1/archive?latitude={a}&longitude={b}&start_date=1990-01-01&end_date=2026-12-17&daily=temperature_2m_min,temperature_2m_max,precipitation_sum&timezone=UTC"
    try: j = json.loads(net.get(u, f"om/{k}.json", timeout=150, wait=8))["daily"]
    except Exception as e: print(k, repr(e)[:100], flush=True); continue
    d = pd.DataFrame(j); d["loc"] = k; o.append(d); print(k, len(d), round(d.precipitation_sum.mean() * 365), round(d.temperature_2m_min.min(), 1), d.isna().sum().sum(), flush=True)
d = pd.concat(o); d["time"] = pd.to_datetime(d.time); d = d.rename(columns=dict(temperature_2m_min="tn", temperature_2m_max="tx", precipitation_sum="pr")); d.to_parquet(net.D / "weather.parquet")
