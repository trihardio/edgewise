import urllib.request, urllib.error, re, json
UA={"User-Agent":"edgewise-research-scout/1.0"}
def get(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30); b=r.read(); return r.status,b
    except urllib.error.HTTPError as e: return e.code,e.read()[:200]
    except Exception as e: return -1,str(e).encode()[:200]
for u in ["https://defillama-datasets.llama.fi/emissionsBreakdown",
 "https://defillama-datasets.llama.fi/emissions/arbitrum",
 "https://defillama-datasets.llama.fi/emissionsList",
 "https://api.llama.fi/emissionsList",
 "https://raw.githubusercontent.com/DefiLlama/defillama-server/master/defi/emissions-adapters/protocols/arbitrum.ts",
 "https://api.github.com/repos/DefiLlama/defillama-server/contents/defi/emissions-adapters/protocols",
 "https://tokenomist.ai/unlocks",
 "https://api.coingecko.com/api/v3/coins/arbitrum?localization=false&tickers=false&market_data=false&community_data=false&developer_data=false",
]:
    s,b=get(u); print(s,len(b),u[:90],"|",b[:100].decode("utf8","replace").replace("\n"," "))
s,b=get("https://tokenomist.ai/unlocks")
t=b.decode("utf8","replace")
print("next_data" , "__NEXT_DATA__" in t, "unlock" , t.lower().count("unlock"))
m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',t,re.S)
print("nextdata len", len(m.group(1)) if m else None)
