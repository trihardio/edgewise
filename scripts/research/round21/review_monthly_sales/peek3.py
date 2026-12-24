import pandas as pd,glob
fs=sorted(glob.glob('scripts/research/round21/monthly_sales/data/cn/*.parquet'))
for f in fs[::14]:
    d=pd.read_parquet(f); r=d[d.rev]; t=pd.to_datetime(r.t,unit='s')+pd.Timedelta(hours=8)
    print(f[-15:-8],len(d),len(r),'code',len(r) and r.code.astype(str).str.len().value_counts().to_dict(),'dom',t.dt.day.min(),t.dt.day.max(),'hr<8.5',((t.dt.hour*60+t.dt.minute)<510).mean())
    for a,b,c in list(zip(t,r.code,r.title))[5:400:200]: print('  ',a,b,c[:70])
