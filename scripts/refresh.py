"""Refresh channels.json: each channel's avatar and its latest regular (non-Shorts) video.

Usage: python3 scripts/refresh.py channels.json
A channel that fails to load keeps its previous entry, so the page never loses a slot.
Exits 1 only when every channel failed (GitHub then emails the failed run).
"""
import html
import http.client
import json
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

# SOCS/CONSENT skip YouTube's EU cookie wall, which otherwise redirects every request
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en", "Cookie": "SOCS=CAI; CONSENT=YES+1"}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
EMOJI = re.compile(r"\s*[☀-➿\U0001F000-\U0001FFFF]️?")


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            return urllib.request.urlopen(req, timeout=20).read()
        except Exception:
            time.sleep(2 + 2 * i)
    return None


def is_short(video_id):
    # /shorts/<id> answers 200 for a Short and redirects to /watch for a regular video
    conn = http.client.HTTPSConnection("www.youtube.com", timeout=20)
    try:
        conn.request("HEAD", f"/shorts/{video_id}", headers=HEADERS)
        return conn.getresponse().status == 200
    finally:
        conn.close()


def clean(title):
    return EMOJI.sub("", html.unescape(title)).strip()


def fetch(handle, kind):
    page = (get(f"https://www.youtube.com/@{handle}") or b"").decode("utf-8", "replace")
    cid = re.search(r'"externalId":"(UC[^"]+)"', page)
    name = re.search(r'<meta property="og:title" content="([^"]+)"', page)
    avatar = re.search(r'<meta property="og:image" content="([^"]+)"', page)
    if not (cid and name and avatar):
        return None
    feed = get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid.group(1)}")
    if not feed:
        return None
    entry = {"h": handle, "n": html.unescape(name.group(1)), "a": avatar.group(1).replace("=s900", "=s176")}
    for e in ET.fromstring(feed).findall("a:entry", NS):
        vid = e.find("yt:videoId", NS).text
        if is_short(vid):
            continue
        entry.update(
            k=kind or "Videos · Shorts",
            t=f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg",
            v=clean(e.find("a:title", NS).text),
            d=e.find("a:published", NS).text[:10],
        )
        return entry
    entry["k"] = kind or "Shorts"  # only Shorts lately: shown as a channel, never as an upload
    return entry


def merge(handles, old, fetcher):
    """New entry per handle where the fetch worked, else last week's; returns (entries, fetched count)."""
    out, ok = [], 0
    for handle, kind in handles:
        new = fetcher(handle, kind)
        ok += new is not None
        entry = new or old.get(handle)
        if entry:
            out.append(entry)
    return out, ok


def read_handles(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        line = line.split("#")[0].strip()
        if line:
            handle, _, kind = line.partition(" ")
            rows.append((handle, kind.strip()))
    return rows


def main(out_path):
    out = Path(out_path)
    old = {c["h"]: c for c in json.loads(out.read_text())} if out.exists() else {}
    handles = read_handles(Path(__file__).with_name("channels.txt"))
    entries, ok = merge(handles, old, lambda h, k: (time.sleep(1), fetch(h, k))[1])
    print(f"fetched {ok}/{len(handles)} channels")
    if ok == 0:
        sys.exit(1)
    out.write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
