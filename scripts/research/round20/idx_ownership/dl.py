"""Slow, polite, resumable downloader. Usage: dl.py list.csv  (columns url,out). One file at a time, named client, skips what is on disk."""
import csv, pathlib, subprocess, sys, time
UA = "paper-research-reader"
def get(url, out, tries=4, pause=1.0):
    out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_size > 200: return True
    tmp = out.with_suffix(out.suffix + ".part")
    for k in range(tries):
        time.sleep(pause * (1 + 4 * k))
        r = subprocess.run(["curl", "-s", "-L", "-f", "-A", UA, "--connect-timeout", "60", "--speed-limit", "200", "--speed-time", "90", "-m", "900", "-o", str(tmp), url])
        if r.returncode == 0 and tmp.exists() and tmp.stat().st_size > 200: tmp.rename(out); return True
        if r.returncode == 22: break          # the server said no (404, 403): do not insist
    tmp.unlink(missing_ok=True); return False
if __name__ == "__main__":
    rows = list(csv.DictReader(open(sys.argv[1]))); bad = 0
    for i, r in enumerate(rows):
        t = time.time(); ok = get(r["url"], r["out"]); bad = 0 if ok else bad + 1
        print(i, len(rows), "ok" if ok else "FAIL", pathlib.Path(r["out"]).name, round(time.time() - t), flush=True)
        if bad >= 25: raise SystemExit("25 failures in a row: stop")
