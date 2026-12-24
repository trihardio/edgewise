"""January choice of the freshness limit (final_fd.py), as a function other scripts can import."""
from us import *
def nested(G,first,NS,top=5):
    mean={n:M.mean(0) for n,(M,I) in G.items()}; o,v,c=np.zeros(T),np.zeros(T),{}
    for Y in range(first,2027):
        m=(yr>=2014)&(yr<Y); s={n:mean[n][m].mean()/mean[n][m].std() for n in NS}; b=max(s,key=s.get); c[Y]=b; k=pick(G[b][0],first=Y,last=Y)[Y]; o[yr==Y]=G[b][0][k][:,yr==Y].mean(0); v[yr==Y]=G[b][1][k][:,yr==Y].mean(0)
    return o,v,c
