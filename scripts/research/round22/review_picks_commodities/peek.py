import pandas as pd,glob
S='scripts/research/'
def s(f,n=2):
    d=pd.read_parquet(f) if not f.endswith('csv') else pd.read_csv(f)
    print(f.split('research/')[1],d.shape,d.index.name,str(d.index[0])[:19],str(d.index[-1])[:19]); print(d.tail(n).to_string()[:700])
s(S+'round19/macro/data/mult/CORN.pq'); s(S+'round19/macro/data/mult/GAS_US.pq')
s(S+'round22/picks_commodities/data/funds.parquet'); s(S+'round22/picks_commodities/data/cot/CORN.csv')
for f in ['insp','sales','vessel']: s(S+f'round21/physical_weekly/data/{f}.parquet')
for f in ['ngs','cpc_dd','lme','esr_signal']: s(S+f'round20/macro_new/data/{f}.parquet')
