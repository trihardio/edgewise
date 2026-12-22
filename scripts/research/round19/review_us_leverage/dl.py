# fresh download of the raw bars, independent of the lab's cache; then compare the two
import yfinance as yf, pandas as pd
T=['QQQ','SMH','SPY','TLT','GLD','TQQQ','SOXL','UPRO','TMF','UGL','BTC-USD','^NDX','^SOX','VUSTX','GC=F','^GSPC','IBIT','FBTC','GBTC','BITO','SOXX','BIL']
d=yf.download(T,start='1985-01-01',auto_adjust=False,actions=False,progress=False,threads=False)
d.to_parquet('data/raw.parquet')
print(d.shape,d.index[0],d.index[-1])
for t in T: 
    c=d['Close'][t].dropna(); print(t,c.index[0].date(),c.index[-1].date(),len(c))
