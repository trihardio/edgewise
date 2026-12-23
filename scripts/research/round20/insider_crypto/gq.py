"""Small client for the public GMX squid (GraphQL, no key)."""
import gzip, json, time, urllib.request


def gq(q, net="arbitrum", tries=6):
    u = f"https://gmx.squids.live/gmx-synthetics-{net}:prod/api/graphql"
    for n in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, json.dumps({"query": q}).encode(), {
                "User-Agent": "paper-research-reader", "Content-Type": "application/json", "Accept-Encoding": "gzip"}), timeout=90)
            b = r.read()
            d = json.loads(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
            if d.get("data"):
                return d["data"]
            err = d.get("errors")
        except OSError as e:
            err = e
        if n == tries - 1:
            raise RuntimeError(err)
        time.sleep(3 * 2**n)
