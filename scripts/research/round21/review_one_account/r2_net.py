"""My own shared account, written before the lab's engine.py was opened. Each book keeps a sub-account inside one account.
Trades of one step are netted per contract; the saving is |sum| against sum of |.|, times the cost rate."""
import numpy as np, pandas as pd, sys, os, pickle
from r1_books import *
sys.stdout.reconfigure(line_buffering=True)
MEME=set('1000PEPE DOGE 1000SHIB 1000FLOKI 1000BONK WIF BOME MEME TURBO NEIRO NEIROETH 1000NEIROCTO 1000MOG 1000000MOG POPCAT BRETT MEW DOGS PNUT GOAT ACT MOODENG PENGU TRUMP MELANIA FARTCOIN SPX 1000CAT 1000CHEEMS 1000WHY 1000X 1000RATS 1000SATS ORDI MYRO SLERF PEOPLE BAN CHILLGUY HIPPO GRIFFAIN AI16Z SWARMS ZEREBRO 1MBABYDOGE 1000000BABYDOGE FWOG GIGA PONKE DEGEN BABYDOGE TST MUBARAK BROCCOLI714 BROCCOLIF3B VINE TOSHI 1000TOSHI KOMA DEGO 1000000BOB BOB USELESS PUMP B2 BANANAS31 TUT SIREN 1000BTT PIPPIN MOTHER USUAL AIXBT ANIME DOOD LAUNCHCOIN HMSTR 1000LUNC'.split())-set('ORDI DEGO B2 1000BTT USUAL AIXBT DOOD LAUNCHCOIN HMSTR 1000LUNC'.split())
A0=int(S.searchsorted(pd.Timestamp('2022-01-01')))
def coin(s): return s.split(':')[-1].removesuffix('USDT')
def rates(meme): return np.array([0.0007 if s.split(':')[-1] in MAJ else (0.0105 if meme and coin(s) in MEME else 0.0015) for s in syms])
def books(names=REF):
    out={}
    for b in names:
        p=L+f'T_{b}.parquet'
        if os.path.exists(p): g,c,dW,j,miss=simT(pd.read_parquet(p))
        else: g,c,dW,j,miss,_=simE(pd.read_parquet(L+f'E_{b}.parquet'))
        out[b]=(g,dW,np.array(j))
    return out
def account(B,q,only=None,double=1.,mode='free',use=None):
    """mode free: equal money each step at no cost. mode charged: books drift, reset to equal at 00:00 every `use` days, every resize charged.
    only: names whose trades may cancel, None = all."""
    q=q*double; names=list(B); n=len(S); K=len(syms)
    st0={b:np.flatnonzero(np.abs(B[b][1]).sum(1))[0] for b in names}
    sep=np.zeros(n);net=np.zeros(n);g=np.zeros(n);cb={b:np.zeros(n) for b in names}
    pos={b:np.zeros(K) for b in names}; sh={b:0. for b in names}
    for i in range(A0,n):
        live=[b for b in names if st0[b]<=i]; N=len(live); a=np.zeros(K); free=np.zeros(K); s=0.
        fresh=any(sh[b]==0 for b in live); 
        reset= mode=='free' or fresh or (S[i].hour==0 and (S[i]-S[A0]).days%use==0)
        for b in live:
            dW,j=B[b][1],B[b][2]; tr=np.zeros(K)
            if mode=='free': tr[j]=dW[i]/N; new=1/N
            else:
                new=1/N if reset else sh[b]
                w=pos[b].copy(); w[j]+=dW[i]*1.0; tr=w*new-pos[b]*sh[b]; pos[b]=w
            sh[b]=new; c=np.abs(tr)@q; s+=c; cb[b][i]=c
            if only is None or b in only: a+=tr
            else: free+=np.abs(tr)
        sep[i]=s; net[i]=(np.abs(a)+free)@q
        g[i]=sum(sh[b]*B[b][0][i] for b in live)
        if mode!='free':
            for b in live:
                x=B[b][0][i]; pos[b]=pos[b]*(1+r0[i])/(1+x); sh[b]*=(1+x)
            t=sum(sh.values()); 
            for b in live: sh[b]/=t
    return g,sep,net,cb
def pr(tag,g,sep,net):
    a,b=daily(g-sep)['2022':],daily(g-net)['2022':]; f=lambda s:100*((1+s).prod()**(365/len(s))-1); dd=lambda s:100*((1+s).cumprod()/(1+s).cumprod().cummax()-1).min()
    y=lambda s:' '.join('%.1f'%(100*((1+v).prod()-1)) for _,v in s.groupby(s.index.year)); m=S>=pd.Timestamp('2022')
    gain=pd.Series((sep-net)[m],S[m]).groupby(S[m].year).sum()*100
    sh=lambda s:s.mean()/s.std()*365**.5
    print(f"{tag:34s} sep {f(a):.1f} S{sh(a):.2f} DD{dd(a):.1f} | net {f(b):.1f} S{sh(b):.2f} DD{dd(b):.1f} | years {y(b)} | cost {100*sep[m].sum()/4.915:.2f} saves {100*(sep-net)[m].sum()/4.915:.2f}/yr by year {' '.join('%.2f'%v for v in gain)}")
    return b
D5=['flow_v2','flow_machine','ml_book','picker','miner']
if __name__=='__main__':
    B=books(); m,o=rates(True),rates(False)
    x=account(B,m); s=pr('meme 1%',*x[:3]); s.to_csv('data/my_net.csv')
    pd.DataFrame(x[3],index=S).loc['2022':].sum().div(4.915/100).round(2).to_csv('data/cost_by_book.csv')
    pr('book rates 0.15%',*account(B,o)[:3])
    pr('costs doubled',*account(B,m,double=2)[:3])
    pr('only five daily books cancel',*account(B,m,only=D5)[:3])
    pr('only five daily, 0.15%',*account(B,o,only=D5)[:3])
    for u in (1,30,365): pr(f'resizing charged, reset {u}d',*account(B,m,mode='charged',use=u)[:3])
