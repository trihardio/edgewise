"""Route D: 3-month change of a commodity's monthly average, known from the 8th calendar day of the next month, into the IDX
stocks that sell it. Bought at the next close; excess over the equal-weight 1bn+ tier. Group = plain list by business (today's knowledge)."""
from lib import *
G=dict(coal="PTBA ADRO ITMG INDY HRUM BYAN KKGI GEMS DOID BUMI BSSR MBAP TOBA MYOH PTRO GTBO ARII DEWA BRAU".split(),
 palm="AALI LSIP SIMP SGRO SSMS TBLA BWPT DSNG PALM SMAR GZCO UNSP JAWA ANJT MGRO".split(), nickel=["INCO","ANTM"], tin=["TINS"], gold=["ANTM","MDKA","PSAB","SQMI"], oil="MEDC ENRG ELSA RUIS ESSA RAJA PGAS".split(), copper=["MDKA"])
m=load(); f=feats(m); Cf=m["Cf"]; idx=Cf.index; U=m["liq"]|m["mid"]; W=pd.read_csv("cache/wb.csv",index_col=0); W.index=pd.PeriodIndex(W.index,freq="M")
rows=[]; pool={20:[],60:[]}
for h in (20,60):
    fw=100*(Cf.shift(-1-h)/Cf.shift(-1)-1); ex=fw.where(U).sub(fw.where(U).mean(axis=1),axis=0)
    for c,g in G.items():
        cols=[f"IDX:{x}" for x in g if f"IDX:{x}" in ex]
        for lb in (1,3):
            rec=[]
            for p in W.index[(W.index>="2004-12")&(W.index<"2019-12")]:
                d=idx.searchsorted((p+1).start_time+pd.Timedelta(days=7)); 
                if d>=len(idx): continue
                v=ex.iloc[d][cols].dropna(); ch=W[c][p]/W[c][p-lb]-1
                if len(v): rec.append((idx[d],ch,v.mean(),fw.iloc[d][v.index].mean()))
            r=pd.DataFrame(rec,columns=["d","ch","x","a"]).set_index("d"); 
            if len(r)<30: continue
            up=r.ch>.05; dn=r.ch<-.05; o=odd(r.index)
            if lb==3: pool[h].append(r[up].x)
            rows.append([c,h,lb,len(r),up.sum(),r.x[up&o].mean(),r.x[up&~o].mean(),r.x[dn&o].mean(),r.x[dn&~o].mean(),r.a[up].mean(),np.corrcoef(r.ch,r.x)[0,1]])
print(pd.DataFrame(rows,columns="com h lb months n_up up_odd up_even dn_odd dn_even up_abs corr".split()).round(2).to_string(index=False))
for h,p in pool.items(): p=pd.concat(p); o=odd(p.index); q=p.groupby(p.index.to_period("Q")).mean(); print("pooled 3m up",h,p[o].mean().round(2),p[~o].mean().round(2),"t",round(q.mean()/q.std()*len(q)**.5,2))
