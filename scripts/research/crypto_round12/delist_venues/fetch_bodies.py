"""F3 step 1b: fetch the article page of every Bybit and OKX delisting notice (plain client name, no disguise) and keep
the article text only -> data/cache/round12_delist/body_<venue>_<n>.txt (n = index in publish-time order).
A refusal (non-200, challenge page, empty article) is recorded in bodies_log.json and the page is skipped, not retried
with another identity."""
from __future__ import annotations

import glob
import html
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "data" / "cache" / "round12_delist"
UA = {"User-Agent": "Edgewise-research"}


def raw_notices() -> list[dict]:
    rows = []
    for f in glob.glob(str(CACHE / "bybit_p*.json")):
        for x in json.loads(Path(f).read_text())["result"]["list"]:
            rows.append({"venue": "bybit", "title": x["title"], "url": x["url"], "desc": x["description"],
                             "t_a": x["dateTimestamp"], "t_b": x.get("publishTime"), "tags": "|".join(x["tags"])})
    for f in glob.glob(str(CACHE / "okx_p*.json")):
        j = json.loads(Path(f).read_text())
        for x in (j["data"][0]["details"] if j["data"] else []):
            rows.append({"venue": "okx", "title": x["title"].strip(), "url": x["url"], "desc": "",
                             "t_a": int(x["businessPTime"]), "t_b": int(x["pTime"]), "tags": ""})
    rows.sort(key=lambda r: (r["venue"], r["t_b"] or r["t_a"], r["url"]))
    for v in ("bybit", "okx"):
        for n, r in enumerate([r for r in rows if r["venue"] == v]):
            r["n"] = n
    return rows


def article_text(page: str, venue: str) -> str:
    if venue == "bybit":
        # Bybit articles carry their rich text as JSON ({"text": ...} nodes) inside a script tag; the visible HTML is only a shell
        parts = [json.loads('"' + x + '"') for x in re.findall(r'"text":"((?:[^"\\]|\\.)*)"', page)]
        j = " ".join(parts)
        if len(j) > 80:
            return re.sub(r"\s+", " ", html.unescape(j))[:6000]
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.DOTALL)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"\s+", " ", t)
    if venue == "okx":
        i = t.find("Article ")
        return t[i:i + 6000] if i >= 0 else ""
    i = t.find("Current Page")
    return t[i:i + 6000] if i >= 0 else ""


def main() -> None:
    log = {}
    for r in raw_notices():
        f = CACHE / f"body_{r['venue']}_{r['n']}.txt"
        if f.exists() and (r["venue"] != "bybit" or len(f.read_text()) > 300 or f.with_suffix(".done").exists()):
            continue
        try:
            req = urllib.request.Request(r["url"], headers=UA)
            with urllib.request.urlopen(req, timeout=30) as resp:
                page, st = resp.read().decode("utf-8", "replace"), resp.status
        except urllib.error.HTTPError as e:
            log[f"{r['venue']}_{r['n']}"] = f"HTTP {e.code}"
            continue
        except Exception as e:  # noqa: BLE001  logged, not fatal
            log[f"{r['venue']}_{r['n']}"] = repr(e)[:100]
            continue
        txt = article_text(page, r["venue"])
        if st != 200 or not txt:
            log[f"{r['venue']}_{r['n']}"] = f"status {st} empty article ({len(page)} bytes)"
            continue
        f.write_text(txt)
        f.with_suffix(".done").write_text("1")  # fetched with the JSON-aware extraction; a short body is then genuinely short
        time.sleep(0.4)
    (CACHE / "bodies_log.json").write_text(json.dumps(log, indent=1))
    print("refusals/errors:", len(log), list(log.items())[:3])


if __name__ == "__main__":
    main()
