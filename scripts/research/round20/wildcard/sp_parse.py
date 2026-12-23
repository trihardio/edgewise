"""S&P 500/400/600 index changes from the Wikipedia tables -> data/sp/changes.parquet (date, index, added, removed, reason, deal)."""
import re
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data/sp"
def clean(x):
    x = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>|<!--.*?-->", "", x, flags=re.S); x = re.sub(r"\{\{(?:NyseSymbol|NasdaqSymbol|nyse|nasdaq)[^|}]*\|([^}|]*)[^}]*\}\}", r"\1", x, flags=re.I)
    x = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", x); x = re.sub(r"\{\{[^}]*\}\}|\[http\S*|'''?|<[^>]+>", " ", x); return re.sub(r"\s+", " ", x).strip()
out = []
for ix in ("500", "400", "600"):
    t = (D / f"s{ix}.txt").read_text(encoding="utf-8"); t = t[t.index('id="changes"'):]; t = t[:t.index("\n|}")]
    for row in re.split(r"\n\|-[^\n]*", t):
        row = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>", "", row, flags=re.S); cells = []
        for ln in row.split("\n"):
            if ln.startswith("|") and not ln.startswith("|+"): cells += re.split(r"\|\|", ln[1:])
        cells = [clean(re.sub(r"^\s*(?:data-sort-value|style|rowspan|align|scope)[^|]*\|(?!\|)", "", c)) for c in cells]
        if len(cells) < 5: continue
        d = pd.to_datetime(cells[0], errors="coerce")
        if pd.isna(d): continue
        out.append((d, ix, cells[1].upper().replace(".", ""), cells[2], cells[3].upper().replace(".", ""), cells[4], " ".join(cells[5:])))
c = pd.DataFrame(out, columns=["date", "ix", "add", "add_nm", "rem", "rem_nm", "why"])
c["deal"] = c.why.str.contains(r"acqui|merg|buyout|taken private|purchas|bought|spun|spin|split|go private|combin|takeover|bankrupt|delist|liquidat", case=False)
c.to_parquet(D / "changes.parquet"); print(c.groupby("ix").agg(n=("date", "size"), a=("date", "min"), b=("date", "max"), deal=("deal", "mean")))
print(c[~c.deal & (c.rem != "")].sample(12, random_state=1)[["date", "ix", "add", "rem", "why"]].to_string(max_colwidth=70))
