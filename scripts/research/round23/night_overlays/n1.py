from over import *
def go(n,q): s3(n,q["ret"],q=q)
m=(yr>=2020)&(np.arange(T)<LAST_T)
for c in (1.,2.): go(f"night x{c}",night(1.,c))
q=night(1.); g=pd.read_csv(O.parent/"nq_shares/data/r_night_100000.csv"); g=pd.Series(g.ret.values,pd.to_datetime(g.date)).reindex(DI).fillna(0).values; print("corr with the lab's night file",np.corrcoef(g[m],q["ret"][m])[0,1].round(3),"held nights",(q["L"][m]>0).mean().round(2),"mean",q["L"][m].mean().round(2)); s3("lab night file, no financing",g)
go("night +1bp a side",night(1.,bp=1)); go("always",night(1.,mode="always")); go("night small 100%",night(1.,small=1.)); go("night 2x size",night(2.))
en=fr("round22/review_refill/returns_engine_a_one_account.csv"); dk=US.desk_new_1.reindex(DI).fillna(0).values; print("daily corr with Engine A, desk, SPY",[np.corrcoef(q["ret"][m],z[m])[0,1].round(2) for z in (en,dk,spy)])
for c in (1.,2.): go(f"over5 auc x{c}",make("over5",cost=c,auc=1)); go(f"over5 auc dayfirst x{c}",make("over5",cost=c,auc=1,dayfirst=.32)); go(f"over5 auc dayfirst small100 x{c}",make("over5",cost=c,auc=1,dayfirst=.32,small=1.))
