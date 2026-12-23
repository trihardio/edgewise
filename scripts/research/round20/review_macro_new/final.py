"""The blind rebuild (soft red wheat sales for Chicago wheat) with real report days: the corrected returns file. Then: were old export numbers rewritten?"""
import re, html, book, chk4
from roll import *
from data_ import RAW
book.daily = chk4.released
V, legs = versions(crop_features()); P, _ = choose(V, legs); B1 = combine(P, legs)[1]; y, y2 = (book_pnl(B1, legs, k)["1998":] for k in (1, 2)); yr = y.groupby(y.index.year).sum()
wk = y.resample("W").sum(); print(stat(y), "2x", stat(y2), "nobest", round(sr(y[y.index.year != yr.idxmax()]), 2), "weeks up", round((wk > 0).mean(), 3), "| periods", {a: round(sr(y[a:b]), 2) for a, b in (("1998", "2004"), ("2005", "2014"), ("2015", "2019"), ("2020", "2022"), ("2023", "2026"))}, "without 2020-22", round(sr(y[(y.index < "2020") | (y.index >= "2023")]), 2))
print(yearly(y)); y.rename("ret").rename_axis("date").round(8).to_csv(D.parent / "returns_physical_book_rebuilt.csv")
lab = pd.read_csv(LD.parent / "returns_physical_book.csv", parse_dates=["date"]).set_index("date").ret; print("corr", round(y.corr(lab), 3), "monthly", round(y.resample("ME").sum().corr(lab.resample("ME").sum()), 3))
num = lambda x: -float(x[1:-1].replace(",", "")) if x.startswith("(") else float(x.replace(",", ""))
def rd(f): t = html.unescape(re.sub(r"<[^>]+>", " ", f.read_text(errors="replace"))); return pd.DataFrame({pd.Timestamp(a): [num(x) for x in b.split()] for a, b in re.findall(r"(\d\d/\d\d/\d{4})((?:\s+\(?-?[\d,]+\)?){6})", t)}).T
new = rd(RAW / "esr/h401.htm")
for f in sorted((RAW / "esr_old").glob("*.htm")): o = rd(f); j = o.index.intersection(new.index); print(f.name, len(o), str(o.index.max())[:10], "weeks fully equal", round((o.loc[j] == new.loc[j]).all(axis=1).mean(), 4))
