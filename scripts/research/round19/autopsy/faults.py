import json; from slice import *
d=json.load(open('data/paper_snapshot.json')); o=d['orders'][0]; print('pending order', {k:o.get(k) for k in('symbol','type','price','ref','created','expires')}, pd.to_datetime(o['created'],unit='s'), 'setup exp',(o.get('setup') or {}).get('expires'))
c=t[t.mkt=='crypto'].sort_values('opened'); eq=1e5
ev=pd.concat([pd.Series(c.risk.values,c.opened.values),pd.Series(-c.risk.values,c.closed.values)]).sort_index().cumsum(); print('max open risk crypto %.1f%%'%(ev.max()/eq*100), pd.to_datetime(ev.idxmax(),unit='s'))
nt=pd.concat([pd.Series(c['not'].values,c.opened.values),pd.Series(-c['not'].values,c.closed.values)]).sort_index().cumsum(); print('max gross notional %.0f%%'%(nt.max()/eq*100))
n=0;p=0;same=0;sp=0
for s,g_ in c.groupby('sym'):
    x=g_.to_dict('records')
    for a in range(len(x)):
        for b in range(a+1,len(x)):
            if x[b]['opened']<x[a]['closed']:
                if x[a]['side']!=x[b]['side']: n+=1;p+=x[a]['pnl']+x[b]['pnl']
                else: same+=1; sp+=x[b]['pnl']
print('opposite positions in one coin at once',n,round(p),'| doubled same side',same,round(sp))
re=0;rp=0
for s,g_ in c.groupby(['sym','side']):
    x=g_.to_dict('records')
    for a,b in zip(x,x[1:]):
        if a['pnl']<0 and 0<=b['opened']-a['closed']<86400: re+=1;rp+=b['pnl']
print('re-entry same coin+side within 24h of a loss',re,round(rp))
print('turnover x equity %.0f'%(2*c['not'].sum()/eq),'fee bps of notional %.1f'%(c.fee.sum()/(2*c['not'].sum())*1e4))
w=c[c.reason=='stop']; print('stop slip R', ((w.r+1).where(w.r<-1)).mean().round(3), 'worst',c.r.min().round(2))
i=t[t.mkt=='idx']; print('IDX R beyond -1 at stops', (i.r[i.reason=='stop']+1).mean().round(2), 'WIDI?', any('WIDI' in x for x in t.sym))
print('ledger pnl sums', c.pnl.sum().round(2), d['accounts']['crypto']['realized'], 'mdd day curve', round((c.sort_values('closed').pnl.cumsum().cummax()-c.sort_values('closed').pnl.cumsum()).max()))
b=json.load(open('../../../../data/portfolio/forward-bot/options.json'))['checks']; print([(pd.to_datetime(x['at'],unit='s'),x['coin'],x['outcome']) for x in b])
