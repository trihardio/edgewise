"""Small public requests, one at a time, spaced out. (net.py is for files over 3 MB.)"""
import json, time, urllib.request, urllib.error


def js(u, tries=4, pause=.25):
    for n in range(tries):
        try:
            time.sleep(pause)
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=20) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404): return f"HTTP {e.code}"
        except OSError as e:
            pass
        time.sleep(3 * (n + 1))
    return "failed"
