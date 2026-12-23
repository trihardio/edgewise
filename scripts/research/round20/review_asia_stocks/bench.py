"""against the market with dividends (0050 adjusted; clean from 2014-01-02), at the same swings, financing at 2% on the borrowed part; and 2x costs on the choices made at 1x"""
from core import *; from dead import fm; import json, warnings; warnings.simplefilter('ignore')
def yb(f):
    q=json.load(open(f))['chart']['result'][0]; a=pd.Series(q['indicators']['adjclose'][0]['adjclose'],pd.to_datetime(np.array(q['timestamp'])+28800,unit='s').normalize()).dropna(); return a[~a.index.duplicated()]
E,T=yb('data/y_0050.TW.json')['2014-06':],yb('data/y_%5ETWII.json')
for nm in('main','tpex'):
    for tag,f in(('lab','../asia_stocks/returns_tw_sales_%s.csv'%nm),('corrected','returns_tw_sales_%s_corrected.csv'%nm)):
        s=pd.read_csv(f,index_col=0,parse_dates=True).ret; m=(1+s).resample('ME').prod()-1
        for bn,B,lo in(('0050 with dividends',E,'2015-02'),('0050 with dividends',E,'2021-01'),('TAIEX price + 3.7% a year',T,'2007-02')):
            if nm=='tpex' and lo[:4]=='2007': continue
            b=B.resample('ME').last().pct_change()+(.037/12 if 'price' in bn else 0); J=pd.concat([m,b],axis=1,keys=['s','b']).dropna()[lo:'2026-11']; w=J.s.std()/J.b.std(); X=np.c_[np.ones(len(J)),J.b]; be=np.linalg.lstsq(X,J.s,rcond=None)[0]; e=J.s-X@be; se=np.sqrt(e.var(ddof=2)*np.linalg.inv(X.T@X)[0,0])
            print(f"{nm} {tag:9s} from {lo} vs {bn:26s} ours {stat(J.s)['cagr']:.1f} sh {stat(J.s)['sh']:.2f} | it {stat(J.b)['cagr']:.1f} sh {stat(J.b)['sh']:.2f} | at our swings x{w:.2f} {stat(J.b*w-(w-1)*.02/12)['cagr']:.1f} | beta {be[1]:.2f} alpha {be[0]*1200:.1f} t {be[0]/se:.1f}")
F=fm()
for b,y0,c0 in(('sii',2004,2007),('otc',2012,2015)):
    A=panel(b,extra_rev=F); G=facts(A); U,S=scores(A,G); Rr=returns(A); yr=pd.to_datetime(A['ent']).year.values
    R={k:{v:book(A,S[v[0]],Rr,v[1],v[2],**a)[0] for v in VERS} for k,a in(('1x',{}),('2x',dict(mult=2.)),('0.5% worse fills',dict(slip=.005)))}; _,ch=chain(R['1x'],A,y0,c0)
    for k in R: x=np.full(A['T'],np.nan); [x.__setitem__(yr==y,R[k][v][yr==y]) for y,v in ch.items() if (yr==y).any()]; s=stat(x); print(b,k,'same choices',f"{s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f}")
    print(b,'spread of the 27 fixed versions',np.percentile([stat(R['1x'][v][yr>=c0])['cagr'] for v in VERS],[0,25,50,75,100]).round(1))
