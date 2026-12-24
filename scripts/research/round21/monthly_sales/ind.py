"""Does the industry's sales surprise add anything (industry names from today's open data file; companies that died have none)? Rank correlation with next month, after the old mix, and top-tenth return."""
import os,sys,pathlib,numpy as np,pandas as pd,pickle,json,warnings; warnings.simplefilter('ignore')
H=pathlib.Path(__file__).resolve().parent; REV=H.parents[1]/'round20/review_asia_stocks'; os.chdir(REV); sys.path.insert(0,str(REV)); sys.argv=['x']; import core
I={x['公司代號']:x['產業別'] for f in('t5.json','t5o.json') for x in json.load(open(H/'data'/f))}; P={b:pickle.load(open(H/f'data/m_{b}.pkl','rb')) for b in('sii','otc')}
base={}
for b,(A,G,K,R,U,S) in P.items():
    r=core.rank(G['sue'],U)
    for t,f in enumerate(A['fms']):
        for i in np.where(np.isfinite(r[t]))[0]:
            g=I.get(A['codes'][i])
            if g: base.setdefault((f,g),[]).append(r[t,i])
mean={k:(np.sum(v),len(v)) for k,v in base.items()}
for b,(A,G,K,R,U,S) in P.items():
    r=core.rank(G['sue'],U); X={k:np.full(U.shape,np.nan) for k in('industry','own_less_industry')}
    for t,f in enumerate(A['fms']):
        for i in np.where(np.isfinite(r[t]))[0]:
            z=mean.get((f,I.get(A['codes'][i])))
            if z and z[1]>=8: m=(z[0]-r[t,i])/(z[1]-1); X['industry'][t,i]=m; X['own_less_industry'][t,i]=r[t,i]-m
    rr=core.rank(R[0],U&np.isfinite(R[0])); mx=core.rank(S['mix'],U)
    for k,v in X.items():
        q=core.rank(v,U); a=[];p=[];top=[]
        for t in range(len(q)):
            j=np.isfinite(q[t])&np.isfinite(rr[t])&np.isfinite(mx[t])
            if j.sum()<100: continue
            a.append(np.corrcoef(q[t][j],rr[t][j])[0,1]); B=np.c_[np.ones(j.sum()),mx[t][j]]; p.append(np.corrcoef(q[t][j]-B@np.linalg.lstsq(B,q[t][j],rcond=None)[0],rr[t][j])[0,1]); top.append(R[0][t][j][q[t][j]>.9].mean()-R[0][t][j].mean())
        T=lambda z:np.mean(z)/np.std(z)*len(z)**.5; print(b,k,'ic %.3f t %.1f | after mix %.3f t %.1f | top tenth %.2f%% t %.1f'%(np.mean(a),T(a),np.mean(p),T(p),np.mean(top)*100,T(top)),flush=True)
