"""Fresh Filing Drift with the rule 'sell a pick that trails IWM after d sessions': limit chosen each January, random cuts of the same size, 2x costs."""
from us import *
import fd; from hedge import hedge
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); B=fd.book(L); i=np.maximum(L["i"],0); g=L["g"]; mc=L["mc"]; rows=[]
cr=np.vstack([np.zeros((1,len(B.J)),"f4"),np.cumsum(np.log1p(np.maximum(B.R,-.99)),0,dtype="f8").astype("f4")]); e0=np.where(np.isfinite(L["eo"]),1/L["eo"],1.)
def trail(d): e=np.minimum(i+d-1,T-1); return e0*np.exp(cr[e+1,B.c]-cr[i+1,B.c])-np.exp(LI[e+1]-LI[i+1])
def grid(cut,d,cost=1.,extra=0):
    M,I=np.zeros((54,T)),np.zeros((54,T))
    for q,(b,c,H,n) in enumerate(VER):
        lo,hi=BANDS[b]; k=np.flatnonzero(L["ok"]&(own<3)&(mc>=lo)&(mc<hi)&(g>c)); M[q],I[q]=B.run(k,H,n,x=np.minimum(np.where(cut&(H>d+extra),i+d+extra,i+H),T+50),cost=cost)
    return M,I
R={d:trail(d) for d in (3,5,10)}; OPT=[None]+[(d,l) for d in (3,5,10) for l in (0.,-.05,-.1)]; no=np.zeros(len(i),bool); G={c:{o:grid(no if o is None else R[o[0]]<o[1],0 if o is None else o[0],c) for o in OPT} for c in (1.,2.)}
def nested(G,first):
    mean={o:M.mean(0) for o,(M,I) in G.items()}; o_,v,c=np.zeros(T),np.zeros(T),{}
    for Y in range(first,2027):
        m=(yr>=2014)&(yr<Y); s={o:mean[o][m].mean()/mean[o][m].std() for o in OPT}; b=max(s,key=s.get); c[Y]=b; k=pick(G[b][0],first=Y,last=Y)[Y]; o_[yr==Y]=G[b][0][k][:,yr==Y].mean(0); v[yr==Y]=G[b][1][k][:,yr==Y].mean(0)
    return o_,v,c
res={}
for c in (1.,2.):
    M0,I0=G[c][None]; r0,v0=chain(M0,pick(M0),I0); h0=hedge(*chain(M0,pick(M0,first=2015),I0))[0]; r,v,ch=nested(G[c],2016); r5,v5,_=nested(G[c],2015); h=hedge(r5,v5)[0]; show(f"costs x{c:.0f}: fresh",r0); s=show("     + exit chosen each January",r); print("     ",ch if c==1 else "",dl(r,r0),"invested",v[yr>=2016].mean().round(2)); show("     fresh hedged",h0); s2=show("     + exit, hedged",h); print("     ",dl(h,h0),"green",np.round(s2["green"],1),flush=True); rows+=[["exit nested",f"x{c}",s["cagr"],s["sh"],""],["exit nested",f"x{c} hedged",s2["cagr"],s2["sh"],""]]
    if c==1: save("filing_drift_fresh_exit",r); save("filing_drift_fresh_exit_hedged",h); base,hb=r0,h0
M=np.mean([G[1.][o][0] for o in OPT[1:]],0); I=np.mean([G[1.][o][1] for o in OPT[1:]],0); Z=chain(M,pick(M),I); show("all nine exits in equal parts",Z[0]); print("     ",dl(Z[0],base)); h=hedge(*chain(M,pick(M,first=2015),I))[0]; show("     hedged",h); print("     ",dl(h,hb))
rng=np.random.default_rng(4); C,C5=pick(G[1.][None][0]),pick(G[1.][None][0],first=2015)
for d,l in ((5,0.),(10,-.05)):
    f=np.nanmean((R[d]<l)[L["ok"]&(own<3)&(g>.97)&(mc<2e9)]); real=grid(R[d]<l,d); rr,rv=chain(real[0],C,real[1]); rh=hedge(*chain(real[0],C5,real[1]))[0]; q=diff(rr,base); qh=diff(rh,hb); a=[]
    for _ in range(60): M,I=grid(rng.random(len(i))<f,d); x,v=chain(M,C,I); y=hedge(*chain(M,C5,I))[0]; a.append((diff(x,base)["eq"],diff(y,hb)["eq"],diff(y,hb)["raw"]))
    a=np.array(a); print(f"out after {d} under {l}: share cut {f:.2f}; equal risk plain {q['eq']:+.1f}, hedged {qh['eq']:+.1f}, hedged raw {qh['raw']:+.1f} | 60 random cuts: mean {a.mean(0).round(1)} best {a.max(0).round(1)}",flush=True)
    late,_=grid(R[d]<l,d,extra=1); x=chain(late,C); print("     one more session of delay",dl(x,base))
trial(rows)
