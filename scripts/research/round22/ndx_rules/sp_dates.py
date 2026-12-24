"""S&P 500/400/600 changes with the notice day, from the wikitext round 20 saved (references carry the release day). -> data/sp_events.parquet (one row per side)"""
import re, sys
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; D = H / "data"; S = H.parents[1] / "round20/wildcard/data/sp"
MON = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.? \d{1,2}, \d{4}"
def dates(x):
    o = re.findall(r"announcements/(\d{8})", x) + re.findall(r"spglobal\.com/(\d{4}-\d{2}-\d{2})", x) + re.findall(r"\|\s*date\s*=\s*(\d{4}-\d{2}-\d{2})", x) + re.findall(r"\|\s*date\s*=\s*(" + MON + ")", x) + re.findall(r"\|\s*date\s*=\s*(\d{1,2} \w+ \d{4})", x) + re.findall(r"/(20\d\d/\d\d/\d\d)/", x)
    return [d for d in (pd.to_datetime(i, errors="coerce") for i in o) if not pd.isna(d)]
def clean(x):
    x = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>|<!--.*?-->", "", x, flags=re.S); x = re.sub(r"\{\{(?:NyseSymbol|NasdaqSymbol|nyse|nasdaq)[^|}]*\|([^}|]*)[^}]*\}\}", r"\1", x, flags=re.I)
    x = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", x); x = re.sub(r"\{\{[^}]*\}\}|\[http\S*|'''?|<[^>]+>", " ", x); return re.sub(r"\s+", " ", x).strip()
out = []
for i in ("500", "400", "600"):
    t = (S / f"s{i}.txt").read_text(encoding="utf-8"); named = {}
    for m in re.finditer(r'<ref\s+name\s*=\s*"?([^">/]+?)"?\s*>(.*?)</ref>', t, re.S): named.setdefault(m[1].strip(), []).extend(dates(m[2]))
    t = t[t.index('id="changes"'):]; t = t[:t.index("\n|}")]
    for row in re.split(r"\n\|-[^\n]*", t):
        dd = [d for m in re.finditer(r"<ref(?:\s[^>/]*)?>(.*?)</ref>", row, re.S) for d in dates(m[1])] + [d for m in re.finditer(r'<ref\s+name\s*=\s*"?([^">/]+?)"?\s*/>', row) for d in named.get(m[1].strip(), [])]
        r = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>", "", row, flags=re.S); cells = []
        for ln in r.split("\n"):
            if ln.startswith("|") and not ln.startswith("|+"): cells += re.split(r"\|\|", ln[1:])
        cells = [clean(re.sub(r"^\s*(?:data-sort-value|style|rowspan|align|scope)[^|]*\|(?!\|)", "", c)) for c in cells]
        if len(cells) < 5: continue
        e = pd.to_datetime(cells[0], errors="coerce")
        if pd.isna(e): continue
        ok = [d for d in dd if 0 < (e - d).days <= 40]; a = min(ok) if ok else pd.NaT      # earliest release that names this change
        w = " ".join(cells[5:])
        for s, tk, n in (("add", cells[1], cells[2]), ("rem", cells[3], cells[4])):
            tk = re.sub(r"[^A-Z]", "", tk.upper())
            if tk: out.append((e, a, i, s, tk, n, w[:140]))
v = pd.DataFrame(out, columns=["eff", "ann", "ix", "side", "t", "name", "why"]); v["deal"] = v.why.str.contains(r"acqui|merg|buyout|taken private|purchas|bought|spun|spin|split|go private|combin|takeover|bankrupt|delist|liquidat", case=False)
v["lead"] = (v.eff - v.ann).dt.days; v = v[v.eff >= "2010-01-01"]; v.to_parquet(D / "sp_events.parquet")
x = v[v.side == "add"]; print(x.groupby(["ix", x.eff.dt.year]).agg(n=("t", "size"), known=("ann", "count"), lead=("lead", "median")).unstack(0).to_string())
print(x[x.ann.notna()].ann.dt.day_name().value_counts().to_dict())
