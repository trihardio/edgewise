import duckdb
c=duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); B='scripts/research/round19/us_factory/data/'
s=[x[0] for x in c.execute(f"select distinct sym from '{B}yh.parquet'").fetchall()]; S=set(s); print(len(S), [x for x in s if '-' in x or '.' in x][:40], len([x for x in s if '-' in x or '.' in x]))
for g in ["SPY BND AGG VCIT MUB HYD LQD HYG JNK BKLN TIP EMB PFF VTI VWO VEA TLT GLD".split(),"GBTC ETHE GDLC LTCN BCHG ETCG MSTR MARA COIN".split(),"GOOG GOOGL FOX FOXA NWS NWSA UA UAA BRK-A BRK-B BRK.B LEN LEN-B HEI HEI-A BF-A BF-B LBRDA LBRDK LBTYA LBTYK DISCA DISCK VIA VIAC RUSHA RUSHB CENTA CENT GEF GEF-B MOG-A CWEN CWEN-A LSXMA LSXMK SIRI BIO BIO-B HUBB HVT HVT-A CRD-A CRD-B AKO-A AKO-B PBR PBR-A".split()]: print({x:(x in S) for x in g})
print(c.execute(f"""select regexp_extract(de,'(ACQUISITION|ACQ|SPAC|BLANK)') k, count(distinct cusip) n from '{B}ftd.parquet' where de like '%ACQ%' group by 1""").fetchall())
print(c.execute(f"""select cusip,any_value(sym) s,any_value(de) de,min(s) a,max(s) b,count(*) n,round(median(p),2) m from '{B}ftd.parquet' where de like '%ACQ%' group by 1 having n>60 order by random() limit 12""").df().to_string())
