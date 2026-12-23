"""Public web preview of a Telegram channel (t.me/s/<channel>), page by page from the newest post backwards.

One request at a time. Each post keeps its own UTC time, so labels are the ones the writer had that day.
Usage: fetch_tg.py <channel>[:stop YYYY-MM-DD[:newest id]] ...   (resumes from the lowest id on disk)
"""
import gzip, html, json, re, sys, time, urllib.request
from pathlib import Path

DATA = Path(__file__).parent / "data"
MSG = re.compile(r'data-post="[^"/]+/(\d+)"(.*?)<time datetime="([^"]+)" class="time"', re.S)
TXT = re.compile(r'js-message_text"[^>]*>(.*?)</div>', re.S)


def page(ch, before):
    u = f"https://t.me/s/{ch}" + (f"?before={before}" if before else "")
    for n in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}), timeout=40)
            b = r.read()
            return gzip.decompress(b).decode("utf8", "replace") if r.headers.get("Content-Encoding") == "gzip" else b.decode("utf8", "replace")
        except OSError as e:
            print("retry", u, e, flush=True)
            time.sleep(4 * 2**n)
    raise SystemExit("gave up")


def run(ch, stop, start=None):
    out = DATA / f"tg_{ch}.jsonl"
    low = min((json.loads(x)["id"] for x in out.open()), default=None) if out.exists() else start
    with out.open("a") as f:
        k = 0
        while low is None or low > 1:
            rows = []
            for i, body, t in MSG.findall(page(ch, low)):
                m = TXT.findall(body)
                txt = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", m[-1]))) if m else ""
                if low is None or int(i) < low:
                    rows.append({"id": int(i), "t": t, "edited": "edited" in body[-400:], "x": txt})
            if not rows:
                break
            for r in sorted(rows, key=lambda r: -r["id"]):
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            low, k = min(r["id"] for r in rows), k + 1
            if k % 100 == 0:
                print(ch, k, low, rows[0]["t"], flush=True)
            if min(r["t"] for r in rows) < stop:
                break
            time.sleep(0.25)
    print("done", ch, low, flush=True)


for a in sys.argv[1:]:
    p = a.split(":")
    run(p[0], p[1] if len(p) > 1 else "2017-01-01", int(p[2]) if len(p) > 2 else None)
