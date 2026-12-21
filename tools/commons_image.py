#!/usr/bin/env python3
"""Find freely licensed Wikimedia Commons photos for an article.

Usage: python3 tools/commons_image.py "Anrich Nortje" [--limit 8]

Prints candidates as JSON with the fields an article needs:
image (1200px thumbnail URL), imageCredit, imageSource (Commons file page),
plus license and description so a person can judge relevance.
Only CC0, public domain, CC BY and CC BY-SA images are returned.
"""
import argparse, html, json, re, sys, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "SportsKeenImageFinder/1.0 (https://sportskeen.com)"
OK_LICENSE = re.compile(r"^(cc0|pd|public domain|cc[- ]by(-sa)?([- ][\d.]+)?)", re.I)


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def search(query, limit):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}", "gsrnamespace": 6, "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1200,
    }
    req = urllib.request.Request(f"{API}?{urllib.parse.urlencode(params)}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    out = []
    for page in (data.get("query", {}).get("pages", {}) or {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        lic = strip_tags(meta.get("LicenseShortName", {}).get("value"))
        if not OK_LICENSE.match(lic):
            continue
        if info.get("width", 0) < 800:
            continue
        author = strip_tags(meta.get("Artist", {}).get("value")) or "Unknown author"
        author = re.sub(r"\s+", " ", author)[:80]
        out.append({
            "title": page.get("title"),
            "description": strip_tags(meta.get("ImageDescription", {}).get("value"))[:200],
            "date": strip_tags(meta.get("DateTimeOriginal", {}).get("value"))[:20],
            "license": lic,
            "image": (info.get("thumburl") or info.get("url") or "").split("?")[0],
            "imageCredit": f"Photo: {author} / {lic}, via Wikimedia Commons",
            "imageSource": info.get("descriptionurl"),
        })
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--limit", type=int, default=8)
    a = ap.parse_args()
    # Commons search sometimes returns no pages for a moment, so retry before giving up.
    results, err = [], None
    for attempt in range(4):
        try:
            results = search(a.query, a.limit)
            err = None
        except Exception as e:
            err = e
        if results:
            break
        time.sleep(2 * (attempt + 1))
    if err and not results:
        print(f"error: {err}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(results, indent=2, ensure_ascii=False))
