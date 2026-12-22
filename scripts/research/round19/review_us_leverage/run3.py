# hindsight in the asset list, and luck shifts
from checks import *
import mine
S='2004'; R,D=parts(); E=book((R+D)/2*3)
def engine(drop=(),only_dip=None):
    old=mine.SETS; mine.SETS=[[a for a in s if a not in drop] for s in old]; r=mine.rotation(); mine.SETS=old
    d=dips(); d[[a for a in drop]]=0.
    return book((norm(r)+norm(d))/2*3)
for d in (['SMH'],['QQQ'],['SPY'],['TLT'],['GLD'],['SMH','QQQ']): 
    r=run(engine(d))[S:]; show('drop '+'+'.join(d),r)
base=run(E)[S:]; b=stats(base); g=np.random.default_rng(1); o=[]; od=[]
n0=idx.get_loc(idx[idx>='1997'][0]); sub=E.iloc[n0:]; Dn=D.iloc[n0:]
for i in range(300):
    s=int(g.integers(60,len(sub)-60)); w=E*0; w.iloc[n0:]=np.roll(sub.values,s,axis=0); z=stats(run(w)[S:]); o.append((z['cagr'],z['sharpe']))
    if i<100: d=D*0; d.iloc[n0:]=np.roll(Dn.values,s,axis=0); z=stats(run(book((R+d)/2*3))[S:]); od.append((z['cagr'],z['sharpe']))
for nme,q in(('whole book shifted',o),('dips shifted, rotation kept',od)):
    q=np.array(q,float); print(nme,'5/50/95 cagr',np.percentile(q[:,0],[5,50,95]).round(1),'sharpe',np.percentile(q[:,1],[5,50,95]).round(2),'share >= engine',(q[:,0]>=b['cagr']).mean(),(q[:,1]>=b['sharpe']).mean())
# contribution by asset (gross log-ish sum), and by dip/rot days
W=(E/LV).shift(1)[S:]; tot=((1+FO)*(1+FI)-1)[S:]; print('avg weight',W.mean().round(2).to_dict(),'sum of daily contribution %/yr',(100*252*(W*tot).mean()).round(1).to_dict())
print('2025 contribution',(100*(W*tot).loc['2025'].sum()).round(1).to_dict())
