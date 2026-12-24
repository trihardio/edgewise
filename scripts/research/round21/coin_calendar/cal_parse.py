"""Coindar posts -> one row per dated event: coin, title, first and last day, when the post came out."""
from cc import *
P = pd.read_parquet(D / "coindar.parquet"); MO = "January February March April May June July August September October November December".split(); mo = {m[:3].lower(): k + 1 for k, m in enumerate(MO)}; MR = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
hd = re.compile(r"^(?:[^\w]*\s)?(.{1,60}?)\s+#?\$?([A-Z0-9]{1,12})(?:\s*\((.+?)\))?$")
def dates(s, ts):
    """(kind, first day, last day) or None. Whole months, quarters and years give None."""
    s = s.strip(); low = s.lower(); y0 = ts.year; T = pd.Timestamp(ts.date())
    if low in ("today", "tomorrow"): d = T + pd.Timedelta(days=int(low == "tomorrow")); return "day", d, d
    ym = re.search(r"(20\d\d)", s); y = int(ym.group(1)) if ym else None; k = "until" if re.match(r"(until|by|before|till)\b", low) else "day"
    def mk(m, d, y):
        try: q = pd.Timestamp(y or y0, m, d)
        except ValueError: return None
        return q + pd.DateOffset(years=1) if y is None and q < T - pd.Timedelta(days=60) else q
    a = re.findall(MR + r"\s+(\d{1,2})(?!\d)", s, re.I)
    if not a: return None
    q = mk(mo[a[0][0].lower()], int(a[0][1]), y); e = q
    if len(a) > 1: e = mk(mo[a[1][0].lower()], int(a[1][1]), y); k = "range"; q = q - pd.DateOffset(years=1) if q is not None and e is not None and q > e else q
    else:
        m = re.search(r"\d{1,2}\s*(?:to|-|–|—)\s*(\d{1,2})(?!\d)", s)
        if m: e = mk(mo[a[0][0].lower()], int(m.group(1)), y); k = "range"
    return None if q is None or e is None else (k, q, e)
isd = lambda s: bool(re.search(r"\b(20\d\d|Today|Tomorrow)\b", s)) and len(s) < 45 and (bool(re.match(r"(?i)(from|until|by|before|till|today|tomorrow|q[1-4]|h[12]|early|late|mid|end|20\d\d|" + MR + ")", s)))
r = []; miss = 0
for x in P.itertuples():
    L = [l.strip() for l in x.text.split(" | ")]; L = [l.strip("| ").strip() for l in L]; L = [l for l in L if l and not l.startswith(("#", "📯", "⚡", "🔗", "🏷", "🇷🇺"))]; i = 0; got = 0
    while i < len(L):
        m = hd.match(L[i].replace("‍", ""))
        if m and m.group(3) and i + 1 < len(L) and re.search(MR, m.group(3)): dt = dates(m.group(3), x.ts); t = re.sub(r"^[^\w]+", "", L[i + 1]); i += 2
        elif m and i + 2 < len(L) and (isd(L[i + 1]) ^ isd(L[i + 2])): a, b = L[i + 1], L[i + 2]; ds, t = (a, b) if isd(a) else (b, a); dt = dates(ds, x.ts); i += 3
        else: i += 1; continue
        got += 1; name, sym = m.group(1).strip(" 🗓️"), m.group(2)
        r.append((x.id, x.ts, x.edited, name, sym, t[:160], *(dt or ("month", pd.NaT, pd.NaT))))
    miss += got == 0
z = pd.DataFrame(r, columns=["id", "ts", "edited", "name", "sym", "title", "kind", "d0", "d1"]); z["d0"] = pd.to_datetime(z.d0, utc=True); z["d1"] = pd.to_datetime(z.d1, utc=True)
print("posts", len(P), "without an event", miss, "events", len(z), z.kind.value_counts().to_dict()); print(z.groupby(z.ts.dt.year).size().to_dict(), "edited by year", z.groupby(z.ts.dt.year).edited.mean().round(3).to_dict())
z = z[z.sym.isin(base)]; z["i"] = z.sym.map(base); top = z.groupby("sym").name.agg(lambda s: s.value_counts().index[0]); amb = z.groupby("sym").name.nunique(); print("in our coins", len(z), z.sym.nunique(), "symbols with 2+ names", (amb > 1).sum())
z.to_parquet(D / "cal.parquet"); q = z[z.kind != "month"]; ld = (q.d0 - q.ts).dt.total_seconds() / 86400; print("lead days", ld.quantile([.05, .25, .5, .75, .95]).round(1).tolist())
top.to_csv(D / "cal_names.csv"); z.groupby(["sym", "name"]).size().reset_index(name="n").sort_values(["sym", "n"], ascending=[True, False]).to_csv(D / "cal_names_all.csv", index=False)
