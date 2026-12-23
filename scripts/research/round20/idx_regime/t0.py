from rg import *
F,Y,cash,idx=load(); r=F.X.pct_change().fillna(0); print('last',Y.iloc[-1].isna().pipe(lambda s:s[s].index.tolist()),'cash%',(cash.groupby(idx.year).sum()*100).round(1).to_dict())
print('IDR last',Y.IDR.dropna().index[-1]); a='2008'
X=F.X; ma=lambda n:X.rolling(n).mean()
S={'hold':X*0+1,'sma200':(X>ma(200))*1.,'sma50>200':(ma(50)>ma(200))*1.,'br50>.4':(F.br50>.4)*1.,'br50>.5':(F.br50>.5)*1.,'br200>.5':(F.br200>.5)*1.,'br50e10>.5':(F.br50.ewm(span=10).mean()>.5)*1.}
for k,w in S.items(): z=acct(w,r,cash)[a:]; show(k,z,cash[a:]); print('   switches/yr',round(float(w[a:].diff().abs().sum()/19),1),'0-cost',met(acct(w,r,cash,0)[a:]))
B=books(idx)
for k in B: show(k,B[k].dropna())
print(B['2011':].fillna(0).corr().round(2).to_string())
