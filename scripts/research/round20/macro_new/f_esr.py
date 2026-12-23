"""USDA weekly export sales since 1990 (one page per crop, last archived copy, June 2025): exports, sales and what is still owed, by marketing year."""
import importlib.util, re, time, net, pandas as pd
sp = importlib.util.spec_from_file_location("bignet", net.D.parents[1] / "net.py"); big = importlib.util.module_from_spec(sp); sp.loader.exec_module(big)
for c in "107 401 801 901 902 1404 1505 101 102 103 104 301 701 1701 1702 1301 1601".split():
    f = net.RAW / "esr" / f"h{c}.htm"
    for n in range(4):
        try:
            big.get(f"https://web.archive.org/web/20250709id_/https://apps.fas.usda.gov/export-sales/h{c}.htm", f, timeout=120)
            if b"Weekly Historical" in f.read_bytes()[:3000]: break
            f.unlink()
        except Exception as e: print(c, repr(e)[:90], flush=True)
        time.sleep(20 * (n + 1))
    if f.exists(): t = f.read_text(errors="ignore"); r = re.findall(r">(\d\d/\d\d/\d{4})</td>", t); print(c, re.search(r"<title>(.*?)</title>", t)[1], len(r), r[:1], r[-1:], flush=True)
    time.sleep(4)
