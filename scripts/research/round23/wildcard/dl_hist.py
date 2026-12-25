"""HistData minute bars since 2000 (Hugging Face copy, UTC). `get PAIR...` downloads, `pack PAIR...` keeps open and close, float32."""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent
if sys.argv[1]=='get':
    sys.path.insert(0,str(H.parents[1]/'round20'))
    from net import get
    for s in sys.argv[2:]:
        if not (H/f'data/h_{s}.parquet').exists(): get(f'https://huggingface.co/datasets/elthariel/histdata_fx_1m/resolve/main/{s}/ticks.parquet',str(H/f'data/raw_{s}.parquet')); print(s,flush=True)
else:
    import pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc, pandas as pd
    for s in sys.argv[2:]:
        o=H/f'data/h_{s}.parquet'; raw=H/f'data/raw_{s}.parquet'
        if o.exists() or not raw.exists(): continue
        t=pq.read_table(raw,columns=['ts','open','close']); ts=pc.cast(pc.cast(t['ts'],pa.timestamp('s','UTC'),safe=False),pa.int64())
        d=pd.DataFrame(dict(open=pc.cast(t['open'],pa.float32()).to_numpy(),close=pc.cast(t['close'],pa.float32()).to_numpy()),index=pd.DatetimeIndex(ts.to_numpy().astype('datetime64[s]'),name='t')); del t
        d=d[~d.index.duplicated()].sort_index(); tmp=H/f'data/{s}.tmp'; d.to_parquet(tmp); tmp.rename(o); raw.unlink()
        print(s,len(d),d.index[0],d.index[-1],(d.groupby(d.index.year).size()//1000).to_dict(),flush=True)
