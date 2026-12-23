"""When was the ETF figure of US day d final? Dated copies of farside.co.uk on web.archive.org against DefiLlama's history of today.
Writes data/farside_copies.csv: day, time of the copy, total then, issuers still blank."""
import collections, csv, datetime as dt, glob, gzip, json, os, re
from pathlib import Path
H = Path(__file__).resolve().parent; S = "/private/tmp/claude-501/s/778506764758/scratchpad/far/"
def rows(path):
    b = open(path, "rb").read(); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; out = {}
    for r in re.findall(r"<tr.*?</tr>", b.decode("utf8", "ignore"), flags=re.S):
        c = [re.sub("<.*?>", "", x).replace("&nbsp;", " ").strip() for x in re.findall(r"<t[dh].*?</t[dh]>", r, flags=re.S)]
        if c and re.fullmatch(r"\d\d? \w{3} \d{4}", c[0]): out[dt.datetime.strptime(c[0], "%d %b %Y").date().isoformat()] = c[1:]
    return out
def num(v):
    v = v.replace(",", "").replace("$", "").strip()
    try: return (-1 if v.startswith("(") else 1) * float(v.strip("()"))
    except ValueError: return None
snap = {}
for p in glob.glob(S + "2*.html"):
    try: r = rows(p)
    except Exception: continue
    if r: snap[dt.datetime.strptime(os.path.basename(p)[:14], "%Y%m%d%H%M%S")] = r
print(len(snap), "readable copies")
ref = {r["day"][:10]: r["total_flow_usd"] / 1e6 for r in json.load(open(H.parent / "onchain/data/etf_flows_20261223_0354utc.json")) if r["gecko_id"] == "bitcoin"}
o = collections.defaultdict(list); diff = []; w = csv.writer(open(H / "data/farside_copies.csv", "w")); w.writerow(["day", "copy_utc", "hours_after_day_end", "total_then", "blank_issuers", "total_now"])
for t, r in sorted(snap.items()):
    for d in ref:
        h = (t - dt.datetime.fromisoformat(d)).total_seconds() / 3600 - 24
        if not -3 <= h < 13: continue
        v = r.get(d); tot = num(v[-1]) if v else None; miss = sum(num(c) is None for c in v[:-1]) if v else 99
        w.writerow([d, t, round(h, 2), tot, miss, ref[d]]); b = "a<00" if h < 0 else "b00-02" if h < 2 else "c02-04" if h < 4 else "d04-06" if h < 6 else "e06-08" if h < 8 else "f08-10" if h < 10 else "g10-13"
        o[d[:4], b].append((tot is not None, tot is not None and abs(tot - ref[d]) <= 1, tot is not None and (tot > 0) == (ref[d] > 0), miss > 0))
        if h >= 4 and (tot is None or abs(tot - ref[d]) > 1): diff.append((d, str(t), tot, ref[d], miss))
for k in sorted(o): x = o[k]; print(k, len(x), *(f"{n} {sum(a[i] for a in x) / len(x):.0%}" for i, n in enumerate(("figure there", "final", "sign right", "an issuer blank"))))
print("not final after 04:00:", len(diff)); [print(x) for x in diff[:12]]
