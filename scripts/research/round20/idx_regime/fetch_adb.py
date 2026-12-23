"""Indonesia 10-year and 2-year rupiah bond yields, daily since 2006: AsianBondsOnline (ADB) public CSV download, one year a call. Put in data/adb.csv.
The newest row is one to two business days old, so a yield dated t is used from session t+2."""
import csv, io, time, pathlib, urllib.request
D = pathlib.Path(__file__).resolve().parent / "data"; rows = []
for code in ("Int_rate_spread_10yrB", "Int_rate_spread_2yrB"):
    for y in range(2006, 2027):
        u = f"https://asianbondsonline.adb.org/downloads/standard_download_csv_v2.php?code={code}&economies=ID&years={y}"
        for k in range(3):
            try: t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read().decode("latin1"); break
            except Exception as e: print(code, y, str(e)[:60]); t = ""; time.sleep(5)
        r = [x for x in csv.reader(io.StringIO(t)) if len(x) == 3 and x[0] == "ID"]; rows += [(code[-5:-1].strip("_"), x[1], x[2]) for x in r]; time.sleep(1.5)
    print(code, len(rows), rows[-1] if rows else None, flush=True)
with open(D / "adb.csv", "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows([("s", "date", "v")] + rows)
