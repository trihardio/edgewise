"""Daily high temperature markets: settled strikes, hourly quotes, and the official NBM station forecast -> chance of each bracket."""
import glob, json, re, numpy as np, pandas as pd, pathlib
from scipy import stats
D = pathlib.Path(__file__).parent
CITY = {"NY": "KNYC", "CHI": "KMDW", "MIA": "KMIA", "LAX": "KLAX", "AUS": "KAUS", "DEN": "KDEN", "PHIL": "KPHL"}
QC = ["t", "ts", "bid", "ask", "bidh", "bidl", "askh", "askl", "pl", "ph", "pm", "vol", "oi"]


def markets(cities=CITY, pre="KXHIGH"):
    out = []
    for c in cities:
        for f in glob.glob(f"{D}/data/mk/{pre}{c}_*.json"): out += [{**m, "city": c} for m in json.load(open(f))["m"]]
    m = pd.DataFrame(out).drop_duplicates("t"); m["d"] = pd.to_datetime(m.e.str.split("-").str[1], format="%y%b%d", errors="coerce"); m = m[m.d.notna()].copy(); m["x"] = pd.to_numeric(m.x, errors="coerce"); m["v"] = m.v.astype(float)
    f, h = m.f.astype(float), m.h.astype(float); g, l = m.st == "greater", m.st == "less"
    m["lo"] = np.where(l, -np.inf, np.where(g, f + .5, f - .5)); m["hi"] = np.where(g, np.inf, np.where(l, h - .5, h + .5)); m["yes"] = (m.r == "yes") * 1.
    return m


def nbs(cy="07", cities=CITY):
    """One row a run and target day: forecast high (18-24 h UTC column) and its published spread."""
    out = []
    for c in cities:
        p = D / f"data/nbs/{cy}_{CITY[c]}.txt"
        if not p.exists(): continue
        for b in p.read_text().split("#")[1:]:
            L = b.splitlines(); d0 = pd.Timestamp(L[0][:8]); row = {l[1:4].strip(): l for l in L[1:]}
            if "UTC" not in row or "TXN" not in row: continue
            U = row["UTC"]; day = d0; last = int(cy)
            pub = pd.to_datetime(L[0][9:], format="%a, %d %b %Y %H:%M:%S GMT", errors="coerce")
            for k in re.finditer(r"\d\d", U[4:]):
                j = k.start() + 4; h = int(k.group()); day = day + pd.Timedelta(days=1) if h < last or (h == last and j > 8) else day; last = h; g = lambda r: (row.get(r, "")[max(0, j - 1):j + 2].strip() or None)
                if h == 0 and g("TXN"): out.append((c, d0, day - pd.Timedelta(days=1), float(g("TXN")), float(g("XND") or 2), pub))
    return pd.DataFrame(out, columns=["city", "run", "d", "fc", "sd", "pub"])


def quotes(cities=CITY, pre="KXHIGH"):
    fr = []
    for c in cities:
        p = D / f"data/pk/{pre}{c}.tsv"
        if p.exists(): fr.append(pd.read_csv(p, sep="\t", names=QC))
        q = D / f"data/pk/ev_{pre}{c}.tsv"
        if q.exists(): fr.append(pd.read_csv(q, sep="\t", names=QC))
    return pd.concat(fr).drop_duplicates(["t", "ts"])


def fee(p): return .07 * p * (1 - p)


def actual(cities=CITY, col="high"):
    out = []
    for c in cities:
        for p in glob.glob(f"{D}/data/cli/{CITY[c]}*.tsv"):
            x = pd.read_csv(p, sep="\t", names=["d", "high", "low"], na_values=["M"]); x["city"] = c; out.append(x)
    x = pd.concat(out); x["d"] = pd.to_datetime(x.d); x["act"] = pd.to_numeric(x[col], errors="coerce"); return x[["city", "d", "act"]].dropna().drop_duplicates(["city", "d"])
