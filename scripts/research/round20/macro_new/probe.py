import json, sys, net
def dbn(q, ds="EIA/PET", n=5):
    j = json.loads(net.get(f"https://api.db.nomics.world/v22/series/{ds}?limit={n}&observations=0&q={q}", timeout=60))
    for s in j["series"]["docs"]: print(s["series_code"], "|", s["series_name"][:110], s.get("indexed_at", "")[:10])
for q in ("WCESTUS1", "WGTSTUS1", "WDISTUS1", "WPULEUS3", "WCRFPUS2", "WRPUPUS2","WGFUPUS2","WDIUPUS2","W_EPC0_SAX_YCUOK_MBBL"):
    try: dbn(q, n=2)
    except Exception as e: print(q, repr(e)[:80])
