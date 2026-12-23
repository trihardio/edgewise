"""Fetch a list of small PDFs (csv: url,out) over one kept connection, one at a time with a pause. Standard library only, so it needs no slot in the queue."""
import csv, http.client, pathlib, sys, time, urllib.parse as U
def main(lst, pause=.5):
    c = None; ok = bad = 0
    for i, r in enumerate(csv.DictReader(open(lst))):
        o = pathlib.Path(r["out"]); u = U.urlsplit(r["url"])
        if o.exists(): continue
        time.sleep(pause)
        try:
            c = c or http.client.HTTPSConnection(u.netloc, timeout=60); c.request("GET", U.quote(U.unquote(u.path)), headers={"User-Agent": "paper-research-reader"}); s = c.getresponse(); b = s.read()
        except Exception: c = None; bad += 1; time.sleep(min(60, 5 * bad)); b = b""; s = None
        if s and s.status == 200 and b[:4] == b"%PDF": t = o.with_suffix(".part"); t.write_bytes(b); t.rename(o); ok += 1; bad = 0
        elif s: bad += 1; c.close(); c = None; time.sleep(2)
        if i % 100 == 0: print(i, ok, s and s.status, time.strftime("%H:%M"), flush=True)
        if bad > 30: raise SystemExit("30 failures in a row: stopped")
    print("done", ok)
if __name__ == "__main__": main(sys.argv[1])
