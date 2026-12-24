# tickers in the titles -> live perp at the first full hour after the notice; one event a coin in 14 days
import pandas as pd,numpy as np,re
R='scripts/research/round21/review_coin_calendar/';P=R+'data/'
syms=open(P+'syms.txt',encoding='utf8').read().split('\n');q=np.load(P+'q.npy',mmap_mode='r');o=np.load(P+'o.npy',mmap_mode='r')
S={}
for i,s in enumerate(syms):
    b=s[:-4]; S.setdefault(re.sub(r'^(1000000|10000|1000|1M)(?=[A-Z])','',b),[]).append(i); S.setdefault(b,[]).append(i)
STOP=set('BTC ETH BNB USDT USDC BUSD TUSD DAI USDP PAX FDUSD USD1 USDE FRAX USTC UST ERC20 BEP20 BEP2 TRC20 EVM TRON BSC OKX MAINNET NFT DEX TOKEN SWAP THE AND NEW WBTC WETH AEUR EURI EUR XUSD RLUSD U'.split())
ix0=pd.Timestamp('2020-01-01',tz='UTC');n=q.shape[1]
first=[int(np.argmax(np.nan_to_num(q[i])>0)) for i in range(len(syms))]
c=pd.read_csv(R+'cand.csv',parse_dates=['t']);rows=[];amb=[]
for r in c.itertuples():
    h=int(np.floor((r.t-ix0)/pd.Timedelta('1h')))+1
    if h<0 or h>=n: continue
    T=r.title; toks=[x.strip() for x in re.findall(r'\(([^()]+)\)',T)]; toks=[y for x in toks for y in re.split(r'[\s,/&]+',x)]
    # network words: "on X Network" with a ticker are the network, keep what precedes " on "
    if r.kind=='B': toks=[y for x in re.findall(r'\(([^()]+)\)',re.sub(r' on .*?(Network|Chain|,|$)',' ',T)) for y in re.split(r'[\s,/&]+',x)]
    m=re.search(r'from\s+(\S+)(?:\s+\([^)]*\))?\s+to\s+([A-Z0-9]{2,})',T)
    if m: toks=[m[1],m[2]]+toks
    if not toks: toks=re.findall(r'\b[A-Z][A-Z0-9]{1,9}\b',T)
    hit=[]
    for k in toks:
        if k in STOP: continue
        for i in S.get(k,[]):
            if first[i]<=h and q[i,h]>0 and i not in hit: hit.append(i)
    pair=bool(re.search(r'\bto\b|\binto\b',T))
    if len(hit)>1 and pair and r.kind=='A': hit=hit[-1:]
    for i in hit: rows.append((r.t,h,r.src,r.kind,syms[i],i,(h-first[i])/24,T))
e=pd.DataFrame(rows,columns='t h src kind sym i age title'.split()).sort_values(['h','t']); last={};keep=[]
for r in e.itertuples():
    ok=r.i not in last or r.h-last[r.i]>=14*24
    keep.append(ok)
    if ok: last[r.i]=r.h
e['keep']=keep; e[e.keep].to_csv(R+'my_events.csv',index=False); e.to_csv(R+'my_events_all.csv',index=False)
k=e[e.keep]; print(len(k),k.t.dt.date.nunique(),k.t.dt.year.value_counts().sort_index().to_dict(),k.groupby(['src','kind']).size().to_dict(),(k.age<60).sum())
