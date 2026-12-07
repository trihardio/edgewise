"""Scout 2a: terms-of-use page of data.binance.vision; print only the sentences that mention automated access / redistribution."""
import re, html
import probe_lib as P
for url in [f"{P.S3}/terms-of-use.html", "https://data.binance.vision/terms-of-use.html"]:
    r = P.get(url)
    print(url, None if r is None else r.status_code, None if r is None else len(r.content))
    if r is not None and r.status_code == 200:
        t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", r.text, flags=re.S); t = html.unescape(re.sub(r"<[^>]+>", " ", t)); t = re.sub(r"\s+", " ", t)
        (P.OUT / "binance_vision_terms.txt").write_text(t)
        print(len(t), "chars; sentences with keywords:")
        for s in re.split(r"(?<=[.;])\s", t):
            if re.search(r"automat|scrap|robot|bot\b|commercial|redistribut|personal|non-commercial|download|license|licence|crawl", s, re.I):
                print("  -", s[:420])
        break
