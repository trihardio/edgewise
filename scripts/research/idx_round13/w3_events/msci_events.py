"""Parse the MSCI public lists (msci_fetch.py) into Indonesian index events and map names to IDX codes.
Event per stock per review: flow = BUY (Standard addition, or Small Cap addition that is not a Standard deletion) or
SELL (Standard deletion, or Small Cap deletion that is not a Standard addition); `st` marks a Standard-index change.
Dates: `announce` = the list's own date line (published after the IDX close; first tradable IDX session = the next
one); `effective` = 'as of the close of <date>'. Names map to codes by first-letter subsequence matching against
today's IDX list (Yahoo screener names) and the 2023 Kaggle list, plus ALIAS for renamed or delisted companies;
unmatched names are written out and counted. Writes msci_events.csv and msci_names.csv.
  .venv/bin/python -I scripts/research/idx_round13/w3_events/msci_events.py"""
import csv, re, sys
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "src"))
import pdftext
RAW = ROOT / "data/results/research/idx_round13/w3_events/msci_raw"
OUT = RAW.parent
ALIAS = {}  # filled after reading msci_names.csv by hand: MSCI name -> IDX code ('' = not in today's list)
ALIAS_FILE = HERE / "msci_alias.csv"
if ALIAS_FILE.exists():
    for r in csv.DictReader(open(ALIAS_FILE)):
        ALIAS[r["msci_name"]] = r["code"]
STOP = {"PT", "TBK", "PERSERO", "THE", "&", "AND", "CO", "COMPANY", "PERUSAHAAN"}


def toks(s):
    s = re.sub(r"\(.*?\)", " ", s.upper()).replace(".", " ").replace(",", " ").replace("-", " ")
    return [t for t in s.split() if t not in STOP]


def subseq(a, b):
    if not a or not b or a[0] != b[0]:
        return False
    it = iter(b)
    return all(ch in it for ch in a)


def score(m, c):
    """Share of MSCI tokens matched, in order, by a first-letter subsequence of a company-name token."""
    j, hit = 0, 0
    for t in m:
        for k in range(j, len(c)):
            if subseq(t, c[k]):
                hit, j = hit + 1, k + 1
                break
    return hit / len(m) if m else 0


def names():
    from edgewise.backtest import batch
    out = {}
    for s, n in batch.universe_rows("idx_all"):
        out.setdefault(s.split(":")[1], n)
    for r in csv.DictReader(open(ROOT / "data/cache/kaggle_ihsg/DaftarSaham.csv")):
        out.setdefault(r["Code"], r["Name"])
    return out


def parse(f):
    lines = pdftext.text(f.read_bytes())
    head = " ".join(lines[:6])
    ann = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s+(\d{4})", head)
    eff = re.search(r"close of\s+(?:business on\s+)?(\w+\s+\d{1,2},\s+\d{4})", " ".join(lines[:12]))
    a = datetime.strptime(" ".join(ann.groups()), "%B %d %Y").date() if ann else None
    e = datetime.strptime(eff.group(1).replace(",", ""), "%B %d %Y").date() if eff else None
    adds, dels, on = [], [], False
    for ln in lines:
        if ln.strip().startswith("MSCI INDONESIA"):
            on = True
            continue
        if on:
            if ln.startswith("MSCI ") or ln.startswith("Page") or ln.isupper() and "," in ln and len(ln) < 40:
                break
            if ln.strip().startswith("Additions"):
                continue
            a_, d_ = ln[:40].strip(), ln[40:].strip()
            if a_ and a_ != "None":
                adds.append(a_)
            if d_ and d_ != "None":
                dels.append(d_)
    return a, e, adds, dels


if __name__ == "__main__":
    nm = names()
    ctoks = {c: toks(n) for c, n in nm.items()}
    reviews = {}
    for f in sorted(RAW.glob("*.pdf")):
        tag, kind = f.stem.split("_")
        a, e, adds, dels = parse(f)
        reviews.setdefault(tag, {})[kind] = (a, e, adds, dels)
    ev, seen = [], {}
    for tag, kinds in reviews.items():
        st = kinds.get("ST", (None, None, [], []))
        sc = kinds.get("SC", (None, None, [], []))
        a = st[0] or sc[0]
        e = st[1] or sc[1]
        if sc[0] and st[0] and sc[0] != st[0] or sc[1] and st[1] and sc[1] != st[1]:
            print("date mismatch", tag, st[:2], sc[:2])
        sets = {"st_add": set(st[2]), "st_del": set(st[3]), "sc_add": set(sc[2]), "sc_del": set(sc[3])}
        for name in set().union(*sets.values()):
            if name in ALIAS:
                code, sc_ = ALIAS[name], 1.0
            else:
                mt = toks(name)
                best = max(ctoks, key=lambda c: (score(mt, ctoks[c]), -abs(len(ctoks[c]) - len(mt))))
                code, sc_ = best, score(mt, ctoks[best])
                if sc_ < 1.0:
                    code = ""
            seen[name] = (code, round(sc_, 2), nm.get(code, ""))
            if not code:
                continue
            if name in sets["st_add"] or (name in sets["sc_add"] and name not in sets["st_del"]):
                flow = "BUY"
            elif name in sets["st_del"] or (name in sets["sc_del"] and name not in sets["st_add"]):
                flow = "SELL"
            else:
                continue
            ev.append({"review": tag, "announce": a, "effective": e, "msci_name": name, "code": code, "flow": flow,
                       "st": int(name in sets["st_add"] or name in sets["st_del"]),
                       "lists": "+".join(k for k, v in sets.items() if name in v)})
    ev.sort(key=lambda r: (str(r["announce"]), r["code"]))
    with open(OUT / "msci_events.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(ev[0])); w.writeheader(); w.writerows(ev)
    with open(OUT / "msci_names.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["msci_name", "code", "score", "idx_name"])
        for k, v in sorted(seen.items()):
            w.writerow([k, *v])
    print("reviews", len(reviews), "names", len(seen), "unmatched", sum(1 for v in seen.values() if not v[0]),
          "events", len(ev), "BUY", sum(r["flow"] == "BUY" for r in ev), "SELL", sum(r["flow"] == "SELL" for r in ev))
    for tag in sorted(reviews, key=lambda t: (t[3:], ["Feb", "May", "Aug", "Nov"].index(t[:3]))):
        k = reviews[tag]
        print(tag, {x: (str(v[0]), str(v[1]), len(v[2]), len(v[3])) for x, v in k.items()})
