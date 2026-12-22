from ml import *
P=Panel(); M=ML(P); T0=pd.read_parquet(HERE/'data/base_T.parquet'); b=pnl(P,T0)
S0="2022-01-01"
fl=[c for c in M.feats if c.startswith(('tk','nf','nbuy','chase','absorb','flow'))]
fu=[c for c in M.feats if c.startswith(('fu','pr'))]
pos=['oi7','oi30','oi_qv','ls7','ls_chg','tta7','ttp7','smart7']; sp=['sp7','sp28','sp_minus_pp7','sp_share14','basis7']
px=[c for c in M.feats if c not in fl+fu+pos+sp]
sets={'pos':pos,'spot':sp,'flow+fund+pos':fl+fu+pos,'flow+fund+spot':fl+fu+sp,'all':M.feats}
for nm,c in sets.items():
  for h in (7,14):
    for lam in ((1,) if nm!='all' else (.1,1,10)):
      S=M.score(c,h,lam); x=pnl(P,book(P,S)); line(f'{nm} h{h} l{lam} c{np.corrcoef(x[S0:],b[S0:])[0,1]:.2f}',x,'a1',S0)
for kind in ('rank',):
  for hl in (None,365):
    S=M.score(M.feats,7,1,kind=kind,halflife=hl); x=pnl(P,book(P,S)); line(f'all {kind} hl{hl}',x,'a1',S0)
S=M.score(fl+fu,7,1,halflife=365); x=pnl(P,book(P,S)); line(f'flow+fund hl365',x,'a1',S0)
# every fact alone, sign by theory-free running sign: what does the zoo look like (information, both halves)
rows=[]
W=lambda c: pnl(P,book(P,M.wide(M.X[:,M.feats.index(c)]),(80,),(7,14)))
Z={}
for c in M.feats:
    x=W(c); Z[c]=x
Z=pd.DataFrame(Z); Z.to_parquet(HERE/'data/zoo.parquet')
g=lambda x:x.mean()/x.std()*365**.5
t=pd.DataFrame({'d':g(Z['2020-09':'2021']),'22-23':g(Z['2022':'2023']),'24-26':g(Z['2024':]),'corr':Z['2022':].corrwith(b['2022':])}).round(2).sort_values('24-26')
print(t.to_string())
