"""Pay Day Yen, second form: a leg is traded only when its expected move (past average in units of the yen's daily swing, times today's swing) beats its round-trip cost. Everything learned from earlier years."""
from fxlib import *; from jpcal import *
import sys
from fx6 import P,K,go,J,yr,stat,yearly,UP_IN,X,DN_OUT
vol=(P['08:00'].diff().abs().where(lambda s:s<.06)*1.2533).rolling(20,min_periods=12).mean().values   # daily swing known at 08:00
pay=go.values>0
def run(margin,mult=1.,who='both',y0=2009,look=99,extra=0.,late=0):
    legs=[]; 
    for side,A,Bx in (('up',UP_IN,X),('dn',X,DN_OUT)):
        for a in A:
            for b in Bx:
                s=1 if side=='up' else -1; r=s*(np.exp(P[b].values-P[a].values)-1)*1e4; base=np.array([K.loc[y,a]+K.loc[y,b] for y in yr]); c=base*mult+extra*2
                z=r/(vol*1e4); pos=np.zeros(len(J),bool)
                for y in range(y0,2027):
                    now=yr==y
                    for grp in ([pay] if who=='pay' else [pay,~pay]):
                        past=grp&(yr<y)&(yr>=y-look)&np.isfinite(z); beta=z[past].mean(); sel=now&grp&np.isfinite(r)&(beta*vol*1e4>margin*base); pos|=sel
                legs.append(pd.Series(np.where(pos,np.nan_to_num(r)-c,0.),J,name=(side,a,b)))
    L=pd.concat(legs,axis=1).loc[f'{y0}':]/1e4; return L
def book(L): return L['up'].mean(axis=1)+L['dn'].mean(axis=1)
if __name__=='__main__':
    L0={}
    for who in ('pay','both'):
        for m in (0,1,1.5,2,3):
            for mult in (1,2):
                L=run(m,mult,who); y=book(L); L0[who,m,mult]=y; print(stat(y,f'{who} margin {m} cost {mult}x'))
            print('   ',yearly(L0[who,m,1]))
    y=book(run(1.5,1,'pay',look=8)); print(stat(y,'pay 1.5, last 8 years only'))
    pd.DataFrame({f'{a} {b} {c}':v for (a,b,c),v in L0.items()}).to_parquet(H/'data/fx9.parquet')
