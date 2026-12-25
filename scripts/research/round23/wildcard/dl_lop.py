import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/'round20'))
from net import get

U='https://huggingface.co/datasets/loppy03/fx-ticks-dukascopy/resolve/main/'
for m in [f"{y}-{k:02d}" for y in range(2015,2027) for k in range(1,13)][:140]:
    try: get(U+f'usdjpy/1min/{m}.parquet',str(H/f'data/lop/{m}.parquet'),tries=2)
    except Exception as e: print(m,str(e)[:80],flush=True)
print('done',len(list((H/'data/lop').glob('*.parquet'))))
