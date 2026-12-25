import yfinance as yf, pandas as pd
R='scripts/research/round23/review_wildcard/data/'
n=yf.download('^N225',start='2000-01-01',end='2026-12-25',progress=False,auto_adjust=False)['Close'].squeeze(); n.to_csv(R+'n225.csv')
s=yf.download('^GSPC',start='2000-01-01',end='2026-12-25',progress=False,auto_adjust=False)['Close'].squeeze(); s.to_csv(R+'gspc.csv')
print(len(n),n.index[0],n.index[-1],len(s),s.index[-1])
wd=pd.bdate_range('2001-01-01','2026-12-24'); miss=wd.difference(n.index); print(len(miss)); print(miss.year.value_counts().sort_index().to_dict())
