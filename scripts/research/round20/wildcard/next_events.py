"""What the two calendar rules would trade next: upgrades still ahead in the notices on disk (Binance and Bybit), and Binance prizes that end after the last bar. Needs fresh notices: delete data/notice/*.tsv and data/bybit/*.tsv, then run the *_dl.sh files."""
import sys; from endfade import *
now = pd.Timestamp(sys.argv[1] if len(sys.argv) > 1 else "2026-12-23 16:00", tz="UTC"); out = []
for x in pd.read_csv(D / "notice/upw.tsv", sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)).itertuples():
    for d in dates(body(x.code), pd.Timestamp(x.ms, unit="ms", tz="UTC")) if body(x.code) else []:
        if d > now: out.append((d, "upgrade", "Binance", x.title[:80]))
MO = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
for f in (D / "bybit/up").glob("*.txt"):
    head, _, rest = f.read_text(encoding="utf8").partition("\n")
    for m in re.finditer(r"([A-Z][a-z]{2})[a-z]* (\d{1,2}), (20\d\d),? (?:at )?(\d{1,2}):(\d\d) ?([AP]M)? ?\(?UTC", rest):
        d = pd.Timestamp(int(m[3]), MO.get(m[1], 1), int(m[2]), tz="UTC") + pd.Timedelta(hours=int(m[4]) % 12 + (12 if m[6] == "PM" else 0))
        if d > now: out.append((d, "upgrade", "Bybit", head.split("\t")[1][:80]))
for x in pd.read_csv(D / "notice/promo.tsv", sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)).itertuples():
    ds = [pd.Timestamp(m, tz="UTC") for m in re.findall(r"(20\d\d-\d\d-\d\d \d\d:\d\d)", body(x.code))]
    if len(ds) > 1 and ds[1] > now and x.ms > 1.79e12 and coins(x.title): out.append((ds[1], "prize end", "Binance", x.title[:80]))
print(*[f"{d:%Y-%m-%d %H:%M} {k:9s} {v:7s} {t}" for d, k, v, t in sorted(set(out))], sep="\n")
