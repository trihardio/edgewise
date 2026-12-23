"""WASDE text reports to a table: report date, crop, ending stocks and total use for the running season as printed last month and this month."""
import re, json, net, numpy as np, pandas as pd
REL = json.load(open(net.D / "esmis_wasde.json"))["dates"]
SEC = [("WHEAT", r"^\s*U\.?S\.? Wheat Supply and Use"), ("CORN", r"^\s*U\.?S\.? Feed Grain and Corn Supply and Use"), (None, r"^\s*U\.?S\.? Sorghum"), ("RICE", r"^\s*U\.?S\.? Rice Supply"), ("SOY", r"^\s*U\.?S\.? Soybeans and Products Supply"), ("SUGAR", r"^\s*U\.?S\.? Sugar Supply"), (None, r"^\s*Mexico Sugar"), ("COTTON", r"^\s*U\.?S\.? Cotton Supply"), (None, r"^\s*World .*Supply and Use"), (None, r"Wheat by Class")]
WORLD = [("W_WHEAT", r"World Wheat Supply and Use"), ("W_CORN", r"World Corn Supply and Use"), ("W_COTTON", r"World Cotton Supply and Use"), ("W_SOYBEAN", r"World Soybean Supply and Use"), ("W_SOYMEAL", r"World Soybean Meal Supply"), ("W_SOYOIL", r"World Soybean Oil Supply"), ("W_RICE", r"World Rice Supply")]
MON = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
num = lambda s: [float(x.replace(",", "")) for x in re.findall(r"(?<![\w/])-?\d[\d,]*\.?\d*(?![\w/])", s)]
def one(t):
    m = re.search(r"WASDE\s*-\s*(\d+)(?:(?:(?!WASDE).){0,900}?)(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s*(\d{4})", t, re.S) or re.search(r"()(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s*(\d{4})", t[:6000])
    if not m:
        m = re.search(r"WASDE\s*-\s*\d+\s*-\s*\d+\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})", t); q = [x for x in REL if m and x[:7] == f"{m[2]}-{MON[m[1]]:02d}"]
        if not q: return []
        d = pd.Timestamp(q[0])
    else: d = pd.Timestamp(int(m[4]), MON[m[2]], int(m[3]))
    cur, sub, o = None, None, {}

    for l in t.splitlines():
        for k, rx in SEC:
            if re.search(rx, l): cur, sub = k, k
        if cur is None: continue
        s = l.strip()
        if cur == "CORN":
            if re.match(r"FEED GRAINS", s): sub = "FEED"
            if re.match(r"CORN\b", s): sub = "CORN"
        if cur == "SOY":
            if re.match(r"SOYBEANS?\b\s*:?\s*$|SOYBEANS\b", s): sub = "SOYBEAN"
            if re.match(r"SOYBEAN OIL", s): sub = "SOYOIL"
            if re.match(r"SOYBEAN MEAL", s): sub = "SOYMEAL"
        if sub in (None, "FEED", "SOY"): continue
        f = "end" if re.match(r"Ending Stocks", s, re.I) else "use" if re.match(r"(Use, Total|Total Use|Use,Total|Disappearance, Total|Total,? Use)", s, re.I) or (sub == "COTTON" and re.match(r"Total\b", s)) else "sup" if re.match(r"(Supply, Total|Total,? Supply)", s, re.I) else "prod" if re.match(r"Production\b", s) else None
        if f and (sub, f) not in o:
            v = num(re.sub(r"\d+/", " ", re.sub(r"^[A-Za-z ,()]+", "", s)))
            if len(v) >= 3: o[sub, f] = (v[-2], v[-1], v[-3], len(v))
    return [dict(d=d, crop=c, item=f, prev=v[0], now=v[1], last=v[2], n=v[3]) for (c, f), v in o.items()]
if __name__ == "__main__":
    r = []; bad = []
    for f in sorted((net.RAW / "wasde").iterdir()):
        x = one(f.read_bytes().decode("latin1")); r += x
        if len(x) < 8: bad.append((f.name[-30:], len(x)))
    d = pd.DataFrame(r).drop_duplicates(["d", "crop", "item"], keep="last").sort_values("d"); d.to_parquet(net.D / "wasde.parquet"); print(len(d), d.d.nunique(), "bad", len(bad), bad[:12]); print(d.pivot_table(index=d.d.dt.year, columns="crop", values="now", aggfunc="count").tail(34).to_string())
    e = d[d.item == "end"].copy(); e["rev"] = np.log(e.now / e.prev); print(e.groupby("crop").rev.describe().round(3).to_string()); print(e[e.rev.abs() > .7].head(12).to_string())
