import urllib.request, re, io, zipfile, csv
UA={"User-Agent":"edgewise-research-scout/1.0"}
B="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
def keys(prefix):
    out=[];marker=""
    while True:
        x=urllib.request.urlopen(urllib.request.Request(f"{B}?prefix={prefix}"+(f"&marker={marker}" if marker else ""),headers=UA),timeout=30).read().decode()
        ks=re.findall(r"<Key>([^<]+\.zip)</Key>",x); out+=ks
        if "<IsTruncated>true" in x: marker=ks[-1]
        else: break
    return out
for s in ["BTCUSDT","DOGEUSDT","WIFUSDT"]:
    k=keys(f"data/futures/um/daily/metrics/{s}/")
    print(s,"metrics files",len(k),"first",k[0][-14:-4],"last(live check)",k[-1][-14:-4])
k=keys("data/futures/um/daily/metrics/BTCUSDT/")
f=[x for x in k if "2022-03-01" in x][0]
z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"https://data.binance.vision/{f}",headers=UA),timeout=60).read()))
rows=list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
print("2022-03-01 BTCUSDT rows",len(rows)-1,"cols",rows[0]); print(rows[1])
