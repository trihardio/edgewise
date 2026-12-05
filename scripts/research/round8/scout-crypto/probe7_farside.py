import urllib.request, re, html
UA={"User-Agent":"edgewise-research-scout/1.0"}
t=urllib.request.urlopen(urllib.request.Request("https://farside.co.uk/bitcoin-etf-flow-all-data/",headers=UA),timeout=40).read().decode("utf8","replace")
rows=re.findall(r"<tr[^>]*>(.*?)</tr>",t,re.S)
cells=[[html.unescape(re.sub(r"<[^>]+>","",c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",r,re.S)] for r in rows]
cells=[c for c in cells if c]
print("rows",len(cells)); print(cells[0][:14]); 
import datetime as dt
dated=[]
for c in cells:
    try: dated.append((dt.datetime.strptime(c[0],"%d %b %Y").date(),c))
    except: pass
print("dated rows",len(dated),"first",dated[0][0],"last",dated[-1][0])
pre=[d for d,c in dated if d<dt.date(2024,7,1)]
print("rows before 2024-07-01:",len(pre))
