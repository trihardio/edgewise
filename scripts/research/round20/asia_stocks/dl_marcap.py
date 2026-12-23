"""Korea, every KRX stock on every day since 1995, dead ones included (public marcap mirror on GitHub). data/marcap/<year>.parquet"""
import sys, pathlib
B = pathlib.Path(__file__).parent; sys.path.insert(0, str(B.parent))
from net import get
for y in range(2026, 2002, -1):
    p = get(f'https://raw.githubusercontent.com/Horororong/quant-marcap-runner/main/data/krx_equities/yearly/marcap-{y}.parquet', B / f'data/marcap/{y}.parquet', timeout=120, tries=8)
    print(y, p.stat().st_size, flush=True)
