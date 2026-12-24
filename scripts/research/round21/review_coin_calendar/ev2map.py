# tickers in the titles -> live perp at the first full hour after the notice; one event a coin in 14 days
import pandas as pd,numpy as np,re
R='scripts/research/round21/review_coin_calendar/';P=R+'data/'
syms=open(P+'syms.txt',encoding='utf8').read().split('\n');q=np.load(P+'q.npy',mmap_mode='r');o=np.load(P+'o.npy',mmap_mode='r')
S={}
for i,s in enumerate(syms):
    b=s[:-4]; S.setdefault(re.sub(r'^(1000000|10000|1000|1M)(?=[A-Z])','',b),[]).append(i); S.setdefault(b,[]).append(i)
STOP=set('BTC ETH BNB USDT USDC BUSD TUSD DAI USDP PAX FDUSD USD1 USDE FRAX USTC UST ERC20 BEP20 BEP2 TRC20 EVM TRON BSC OKX MAINNET NFT DEX TOKEN SWAP THE AND NEW WBTC WETH AEUR EURI EUR XUSD RLUSD U'.split())
