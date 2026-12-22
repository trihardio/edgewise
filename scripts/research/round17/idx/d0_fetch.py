"""World Bank Pink Sheet monthly averages (free, no key), standard-library xlsx reader -> cache/wb.csv, cut at the seal."""
import re, sys, zipfile, xml.etree.ElementTree as ET
import pandas as pd
N={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
z=zipfile.ZipFile(sys.argv[1])
ss=["".join(t.text or "" for t in si.iter("{%s}t"%N["m"])) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si",N)]
wb=ET.fromstring(z.read("xl/workbook.xml")); names=[s.get("name") for s in wb.find("m:sheets",N)]; rid=[s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id") for s in wb.find("m:sheets",N)]
rel={r.get("Id"):r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
sh=ET.fromstring(z.read("xl/"+rel[rid[names.index("Monthly Prices")]].lstrip("/").removeprefix("xl/")))
rows=[]
for r in sh.iter("{%s}row"%N["m"]):
    d={}
    for c in r.findall("m:c",N):
        v=c.find("m:v",N)
        if v is not None: d[re.match("[A-Z]+",c.get("r"))[0]]=ss[int(v.text)] if c.get("t")=="s" else v.text
    rows.append(d)
hdr=next(r for r in rows if any("Coal, Australian" in str(v) for v in r.values()))
want={"Coal, Australian":"coal","Palm oil":"palm","Nickel":"nickel","Gold":"gold","Crude oil, average":"oil","Tin":"tin","Copper":"copper"}
col={w:next(k for k,v in hdr.items() if str(v).strip().rstrip("* ")==n) for n,w in want.items()}
b=[r for r in rows if re.fullmatch(r"\d{4}M\d{2}",str(r.get("A","")))]
out=pd.DataFrame({w:pd.to_numeric([r.get(c) for r in b],errors="coerce") for w,c in col.items()},index=[r["A"].replace("M","-") for r in b])
out=out[(out.index>="2000-01")&(out.index<="2019-12")]; out.to_csv(sys.argv[2]); print(out.iloc[[0,100,-1]].round(1).to_string())
