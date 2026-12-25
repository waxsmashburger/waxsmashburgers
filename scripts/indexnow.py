#!/usr/bin/env python3
"""Tell Bing (and other IndexNow engines) which pages changed.

  python3 scripts/indexnow.py --all                 # every URL in the sitemap
  python3 scripts/indexnow.py --changed A..B        # pages changed between two commits
  python3 scripts/indexnow.py URL [URL ...]         # specific URLs

The key file website/<KEY>.txt must be live on the site. The GitHub workflow
.github/workflows/indexnow.yml runs --changed after every push to main.
"""
import json, os, re, subprocess, sys, time, urllib.request

HOST = "waxsmashburgers.com"
SITE = "https://" + HOST
KEY = "6a587b1291f9bb2f1e8d9e93d54ad761"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "website")


def sitemap_urls():
    with open(os.path.join(WEB, "sitemap.xml")) as f:
        return re.findall(r"<loc>([^<]+)</loc>", f.read())


def changed_urls(rng):
    out = subprocess.check_output(
        ["git", "diff", "--name-only", rng, "--", "website/"], cwd=ROOT, text=True)
    files = [l.strip() for l in out.splitlines() if l.strip()]
    urls = []
    for f in files:
        if not f.endswith("index.html"):
            continue
        path = f[len("website/"):-len("index.html")]
        urls.append(SITE + "/" + path)
    known = set(sitemap_urls())
    return [u for u in urls if u in known]


def wait_for_key(tries=20):
    url = "%s/%s.txt" % (SITE, KEY)
    for _ in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                if r.read().decode().strip() == KEY:
                    return True
        except Exception:
            pass
        time.sleep(15)
    return False


def submit(urls):
    body = json.dumps({"host": HOST, "key": KEY,
                       "keyLocation": "%s/%s.txt" % (SITE, KEY),
                       "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--all":
        urls = sitemap_urls()
    elif argv[0] == "--changed":
        urls = changed_urls(argv[1])
    else:
        urls = argv
    if not urls:
        print("No page changes to submit.")
        return 0
    if not wait_for_key():
        print("Key file is not live yet; not submitting.")
        return 1
    status = submit(urls)
    print("IndexNow %s for %d URL(s):" % (status, len(urls)))
    for u in urls:
        print("  " + u)
    return 0 if status in (200, 202) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
