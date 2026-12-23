"""the 200-day brake, today's list against the lab's, and the fresh stretches on their own"""
from core import *; from dead import fm; import re, json, warnings; warnings.simplefilter('ignore')
from final_ds import ds,dy
q=json.load(open('data/y_%5ETWII.json'))['chart']['result'][0]; T=pd.Series(q['indicators']['quote'][0]['close'],pd.to_datetime(np.array(q['timestamp'])+28800,unit='s').normalize()).dropna(); ma=T.rolling(200).mean()
txt=open('../asia_stocks/data/live.txt').read().split('otc version')
F=fm()
for b,nm,part,ks,K,kp in(('sii','main',txt[0],'mix',20,4),('otc','tpex',txt[1],'four',40,2)):
    A=panel(b,extra_rev=F); s=pd.read_csv(f'returns_tw_sales_{nm}_corrected.csv',index_col=0,parse_dates=True).ret; g=s.copy(); prev=True
    for a,z,sg in zip(A['ent'],list(A['ent'][1:])+[np.datetime64('2027-01-01')],A['sig']):
        now=bool(T[:sg].iloc[-1]>ma[:sg].iloc[-1]) if len(T[:sg])>200 else True; k=(g.index>=a)&(g.index<z)
        if not k.any(): prev=now; continue
        if not now: g[k]=0
        if now!=prev: g.iloc[np.flatnonzero(k)[0]]-=.006
        prev=now
    print(nm,'with the 200-day brake',ds(g),dy(g)); L=pd.read_csv(f'../asia_stocks/returns_tw_sales_{nm}_200d.csv',index_col=0,parse_dates=True).ret; print('   lab brake',ds(L)); print('   brake without 2008',ds(g[g.index.year!=2008]),'| full, without 2008',ds(s[s.index.year!=2008]))
    if nm=='main': print('   2007-2011, not seen when the facts were fixed:',ds(s[:'2011']),'lab',ds(pd.read_csv('../asia_stocks/returns_tw_sales_main.csv',index_col=0,parse_dates=True).ret[:'2011']))
    G=facts(A); U,S=scores(A,G); _,_,H=book(A,S[ks],returns(A),K,kp,detail=True,last=True); mine={A['codes'][i] for i in H[-1][1]}; lab=set(re.findall(r'(\d{4}) \S+ score',part)); print('   December 2026 list',ks,K,kp,'lab',len(lab),'mine',len(mine),'same',len(lab&mine)); o=np.argsort(-np.nan_to_num(S[ks][-1],nan=-1)); rk={A['codes'][i]:n for n,i in enumerate(o)}; print('   lab names ranked by me inside the keep band',sum(rk[c]<K*kp for c in lab))
