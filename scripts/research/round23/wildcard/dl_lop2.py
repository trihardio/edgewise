"""Quoted spreads of three more pairs (every third month) from the same Dukascopy copy."""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/'round20'))
from net import get
for p in ('eurusd','gbpusd','audusd'):
    for y in range(2015,2027):
        for k in (3,6,8,12):
            if (y,k)>(2026,8): continue
            try: get(f'https://huggingface.co/datasets/loppy03/fx-ticks-dukascopy/resolve/main/{p}/1min/{y}-{k:02d}.parquet',str(H/f'data/lop_{p}/{y}-{k:02d}.parquet'),tries=3)
            except Exception as e: print(p,y,k,str(e)[:80],flush=True)
    print(p,len(list((H/f'data/lop_{p}').glob('*.parquet'))),flush=True)
