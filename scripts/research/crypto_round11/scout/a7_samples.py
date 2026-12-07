"""Scout 2a: download one small sample file of each interesting archive dataset, print header + 2 rows + row count (zip read in memory,
the zip itself is kept under data/cache/round11_probe/)."""
import io, zipfile
import probe_lib as P
(P.PROBE / "binance_vision").mkdir(parents=True, exist_ok=True)
S = P.S3
items = {
 "metrics_GALA_2021-12-01": "data/futures/um/daily/metrics/GALAUSDT/GALAUSDT-metrics-2021-12-01.zip",
 "metrics_GALA_2022-03-15": "data/futures/um/daily/metrics/GALAUSDT/GALAUSDT-metrics-2022-03-15.zip",
 "metrics_ENA_2026-12-01": "data/futures/um/daily/metrics/ENAUSDT/ENAUSDT-metrics-2026-12-01.zip",
 "bookDepth_BTC_2023-01-01": "data/futures/um/daily/bookDepth/BTCUSDT/BTCUSDT-bookDepth-2023-01-01.zip",
 "liq_um_data3_BTC_2023-06-25": "data3/liquidationSnapshot/BTCUSDT/BTCUSDT-liquidationSnapshot-2023-06-25.zip",
 "liq_cm_BTCUSD_PERP_2023-06-25": "data/futures/cm/daily/liquidationSnapshot/BTCUSD_PERP/BTCUSD_PERP-liquidationSnapshot-2023-06-25.zip",
 "premiumIdx_BTC_1h_2024-01-01": "data/futures/um/daily/premiumIndexKlines/BTCUSDT/1h/BTCUSDT-1h-2024-01-01.zip",
 "fundingRate_GALA_2021-09": "data/futures/um/monthly/fundingRate/GALAUSDT/GALAUSDT-fundingRate-2021-09.zip",
}
for name, key in items.items():
    r = P.get(f"{S}/{key}", gap=0.3)
    if r is None or r.status_code != 200:
        print(name, "STATUS", None if r is None else r.status_code); continue
    (P.PROBE / "binance_vision" / (name + ".zip")).write_bytes(r.content)
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        txt = z.read(z.namelist()[0]).decode()
    ln = txt.splitlines()
    print(f"{name}: zip {len(r.content)} B, rows {len(ln)-1}, unzipped {len(txt)} B\n   {ln[0]}\n   {ln[1] if len(ln)>1 else ''}\n   {ln[-1] if len(ln)>2 else ''}")
