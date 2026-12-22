import sys,os; os.environ['TAG']='_t2'; sys.argv=['x','2','v']
exec(open('mybook.py').read().split("if __name__")[0])
pos=pd.read_parquet(D/'mypos_base_lag2.parquet').astype(float)
px=pd.read_parquet(D/'my_px.parquet')[names].reindex(idx); px.loc[px.index>cut]=e['px'].loc[idx>cut]; px=px.ffill(limit=10).abs()
fr=(pos/sig*px).fillna(0); gr=fr.abs().sum(axis=1); one=pos.div(gr.replace(0,np.nan),axis=0)
q=(one/sig).fillna(0); held=q.shift(2).fillna(0)
# return per 1x gross: contracts*change, notional = contracts*px, capital = 1
g=held*c0; tc=(held-held.shift().fillna(0)).abs()*sig*flat+2*held.abs()*sig*flat*roll; r1=(g-tc.fillna(0).mul(pre,axis=0)).sum(axis=1)
r1=r1['2000':]; print('my 1x',stats(r1),'16+',stats(r1,'2016'))
lab=pd.read_csv(H.parent/'macro/returns_trend_carry_1x.csv',index_col=0,parse_dates=True).ret['2000':]; print('lab 1x',stats(lab),'corr',round(r1.corr(lab),3))
r1.rename_axis('date').rename('ret').to_csv(H/'returns_trend_carry_1x_review.csv')
sc=scale(pnl(pos)[1]); lev=(gr*sc)['2000':]; print('gross at 10% vol mean',round(lev.mean(),1),'max',round(lev.max(),1))
tot=(fr.abs().mul(sc,axis=0))['2000':].mean(); print('bond share',round(tot[cls=='Bond'].sum()/tot.sum(),2))
# luck: positions held years late, gross
G=lambda h:(h*c0/1).sum(axis=1)
cq=(pos/sig).fillna(0); base=G(cq.shift(2).fillna(0)); 
def risk(h): return h
rng=np.random.default_rng(0); out=[]
for d in rng.integers(500,3500,60):
    x=pos.shift(int(d)); y=((x/sig).shift(2).fillna(0)*c0).sum(axis=1); y=y*scale(y); y=y['2000':]; out.append(y.mean()/y.std()*252**.5)
b=(base*scale(base))['2000':]; print('gross real',round(b.mean()/b.std()*252**.5,2),'delayed median/95/max',np.percentile(out,[50,95,100]).round(2))
# flat bars / jumps by year
z=(chg/sig.shift()); 
for a in range(1998,2027,4): 
    s=slice(str(a),str(a+3)); print(a,'markets',int(live.loc[s].iloc[-1].sum()),'zero-change days %',round(100*float((chg.loc[s]==0).sum().sum()/chg.loc[s].notna().sum().sum()),1),'|z|>8 bars',int((z.loc[s].abs()>8).sum().sum()))
big=(held*c0).loc['2000':].stack(); contrib=(cq.shift(2).fillna(0)*c0).mul(sc,axis=0)['2000':]; s=contrib.stack(); t=s.abs().nlargest(6); print(s[t.index].round(4).to_string())
pm=contrib.sum().sort_values(ascending=False); print('top10 markets share',round(pm[:10].sum()/pm.sum(),2),pm[:10].round(2).to_dict())
rest=[n for n in names if n not in pm.index[:10]]; y=contrib[rest].sum(axis=1); print('gross SR without 10 best',round(y.mean()/y.std()*252**.5,2))
