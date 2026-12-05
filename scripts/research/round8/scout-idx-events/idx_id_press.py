"""Scout round 8: can the new IDX site (idx.id) press-release list be read with a plain GET, and does it hold index-review / listing items?"""
import re, sys, requests
UA = {"User-Agent": "Mozilla/5.0 (compatible; edgewise-research/0.1)"}
url = sys.argv[1] if len(sys.argv) > 1 else "https://www.idx.id/en/news/press-release/"
r = requests.get(url, headers=UA, timeout=40)
h = r.text
print(r.status_code, len(h))
links = sorted(set(re.findall(r'href="(/(?:en|id)/news/press-release/[^"#?]+)"', h)))
print("press links:", len(links)); print(links[:6])
pages = sorted(set(re.findall(r'[?&]page=(\d+)', h))); print("page params:", pages[:10])
for m in list(re.finditer(r'(?i)LQ45|IDX30|index evaluation|new listing|listing', h))[:5]:
    print("ctx:", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h[max(0, m.start()-120):m.start()+160]))[:260])
