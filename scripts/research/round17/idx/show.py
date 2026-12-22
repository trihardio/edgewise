import pandas as pd,sys
T=pd.read_csv('out/edge_map.csv'); t,h=sys.argv[1],int(sys.argv[2])
d=T[(T.tier==t)&(T.h==h)].drop(columns=['tier','h']); print('univ mean %',d.u.mean().round(2)); print(d.drop(columns='u').round(2).to_string(index=False))
