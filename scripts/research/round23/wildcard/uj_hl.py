"""Dollar/yen minutes with high and low, 07:00 to 16:00 Tokyo, both sources, one table."""
import sys; from fxlib import *; import pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc
sys.path.insert(0,str(H.parents[1]/'round20')); from net import get
raw=get('https://huggingface.co/datasets/elthariel/histdata_fx_1m/resolve/main/usdjpy/ticks.parquet',str(H/'data/raw_uj.parquet'))
t=pq.read_table(raw,columns=['ts','open','high','low','close']); ts=pc.cast(pc.cast(t['ts'],pa.timestamp('s','UTC'),safe=False),pa.int64())
d=pd.DataFrame({k[0]:pc.cast(t[k],pa.float32()).to_numpy() for k in ('open','high','low','close')},index=pd.DatetimeIndex(ts.to_numpy().astype('datetime64[s]'))); del t
d=d[d.index<'2017-01-02']; d.index=(d.index-pd.Timedelta(hours=5)).tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').tz_convert('Asia/Tokyo').tz_localize(None)
R=H.parents[3]/'data/cache/lit_amd/raw'; o=[d[d.index.notna()]]
for y in range(2017,2027):
    x=pd.read_parquet(R/f'USDJPY_1m_{y}.parquet',columns=['time','open','high','low','close']); i=pd.DatetimeIndex(x.time); i=i.tz_localize('UTC') if i.tz is None else i
    x.index=i.tz_convert('Asia/Tokyo').tz_localize(None); x=x.drop(columns='time').astype('float32'); x.columns=list('ohlc'); o.append(x)
u=pd.concat(o).sort_index(); u=u[~u.index.duplicated()]; u=u[(u.index.hour>=7)&(u.index.hour<16)]; u.to_parquet(H/'data/uj_hl.parquet'); raw.unlink(); print(len(u),u.index[0],u.index[-1],(u.groupby(u.index.year).size()//1000).to_dict())
