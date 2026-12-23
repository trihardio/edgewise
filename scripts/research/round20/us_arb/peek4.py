import duckdb
c=duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); B='scripts/research/round19/us_factory/data/'
t="GBTC ETHE GDLC LTCN BCHG ETCG OBTC BITW GSOL GLNK GXLM HZEN ZCSH GBAT MANA GLIV FILG GSUI GTAO GAVA GXRP BTC ETH GDOG".split()
print(c.execute(f"select sym,min(d) a,max(d) b,count(*) n,round(median(c*v)) dv from '{B}yh.parquet' where sym in ({','.join(repr(x) for x in t)}) group by 1").df().to_string())
q=c.execute(f"select sym,min(d) a,max(d) b,count(*) n from '{B}yh.parquet' group by 1").df(); S=set(q.sym)
# share classes: same root with -A/-B, or known letters
r=sorted(x for x in S if '-' in x and x.split('-')[1] in ('A','B','C') ); print(len(r), " ".join(r))
