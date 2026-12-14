"""Static checks on the page source (stdlib + node, no installs).

Usage: python -I static_check.py SITE_DIR ENTRY_HTML WORK_DIR NODE_BIN

Checks
  S1  syntax: every inline <script> (classic -> node --check as .js, type=module -> .mjs),
      every inline on*="" handler attribute, and every local *.js file under SITE_DIR.
      Inline JSON blocks (application/json, ld+json, importmap) are parsed with json.
  S2  external hosts: every <script src>, <link href> (stylesheet/preload/modulepreload),
      CSS @import / url(), and any absolute http(s) URL inside scripts must be on the
      team allow list. Also warns when a CDN URL has no exact pinned version.
  S3  forbidden calls: alert( confirm( prompt( print( window.print / .print( in script code.
  S4  warnings: <a download>, createObjectURL+download, window.open, localStorage /
      sessionStorage / indexedDB without try, fetch() to an absolute URL, http:// URLs,
      missing <meta viewport>, missing <title>, missing <meta name="claude:search">.
Exit status 1 if any FAIL, else 0. Prints one line per finding.
"""
import json
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

# Team allow list (BRIEF + T3 task). unpkg is allowed by the artifact CSP but not
# mentioned in BRIEF.md, so it is accepted with a WARN.
ALLOWED = [("cdnjs.cloudflare.com", "/"), ("cdn.jsdelivr.net", "/npm/"),
           ("fonts.googleapis.com", "/"), ("fonts.gstatic.com", "/"), ("unpkg.com", "/")]
WARN_HOSTS = {"unpkg.com": "allowed by artifact CSP, but BRIEF names only cdnjs/jsdelivr"}
JS_TYPES = {"", "text/javascript", "application/javascript", "module"}
JSON_TYPES = {"application/json", "application/ld+json", "importmap"}

fails, warns, oks = [], [], []


def FAIL(msg): fails.append(msg)
def WARN(msg): warns.append(msg)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.scripts = []      # (type, src, text, line)
        self.links = []        # (rel, href, line)
        self.handlers = []     # (tag, attr, code, line)
        self.styles = []       # (text, line)
        self.downloads = []
        self.meta = {}
        self.title = False
        self._cur = None

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        line = self.getpos()[0]
        for k, v in a.items():
            if k.startswith("on") and v.strip():
                self.handlers.append((tag, k, v, line))
            if k == "style" and v:
                self.styles.append((v, line))
        if tag == "script":
            self._cur = ["script", a.get("type", "").strip().lower(), a.get("src", ""), [], line]
        elif tag == "style":
            self._cur = ["style", None, None, [], line]
        elif tag == "title":
            self.title = True
        elif tag == "link":
            self.links.append((a.get("rel", "").lower(), a.get("href", ""), line))
        elif tag == "meta":
            if a.get("name"):
                self.meta[a["name"].lower()] = a.get("content", "")
        elif tag == "a" and "download" in a:
            self.downloads.append(line)
        if tag in ("img", "source", "video", "audio", "iframe", "embed", "object") and a.get("src", "").startswith(("http:", "https:", "//")):
            WARN(f"line {line}: <{tag} src={a['src']}> remote media is blocked in the artifact (img-src data:/blob:/self only)")

    def handle_data(self, data):
        if self._cur:
            self._cur[3].append(data)

    def handle_endtag(self, tag):
        if self._cur and tag == self._cur[0]:
            kind, typ, src, parts, line = self._cur
            text = "".join(parts)
            if kind == "script":
                self.scripts.append((typ, src, text, line))
            else:
                self.styles.append((text, line))
            self._cur = None


def node_check(node, path):
    r = subprocess.run([node, "--check", path], capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or r.stdout).strip()


def host_ok(url):
    u = urlparse(url if not url.startswith("//") else "https:" + url)
    for host, prefix in ALLOWED:
        if u.hostname == host and u.path.startswith(prefix):
            return True, u
    return False, u


def pinned(u):
    p = u.path
    if u.hostname == "cdn.jsdelivr.net" or u.hostname == "unpkg.com":
        return re.search(r"@\d+\.\d+\.\d+", p) is not None
    if u.hostname == "cdnjs.cloudflare.com":
        return re.search(r"/ajax/libs/[^/]+/\d+\.\d+\.\d+", p) is not None
    return True  # fonts: not versioned


def check_url(url, where):
    if not url or url.startswith(("data:", "blob:", "#", "mailto:", "tel:")):
        return
    if not url.startswith(("http:", "https:", "//")):
        return  # relative = own file
    ok, u = host_ok(url)
    if not ok:
        FAIL(f"{where}: external host not allowed: {url}")
        return
    if url.startswith("http:"):
        WARN(f"{where}: plain http URL: {url}")
    if u.hostname in WARN_HOSTS:
        WARN(f"{where}: {u.hostname} {WARN_HOSTS[u.hostname]}")
    if not pinned(u):
        WARN(f"{where}: CDN URL not pinned to an exact x.y.z version: {url}")


def strip_js_comments_and_strings(code):
    """Crude: remove // and /* */ comments and the contents of quoted strings so that the
    forbidden-call grep does not fire on prose. Template literals keep their ${} parts."""
    out, i, n = [], 0, len(code)
    while i < n:
        c = code[i]
        if code.startswith("//", i):
            j = code.find("\n", i); i = n if j < 0 else j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2); i = n if j < 0 else j + 2
        elif c in "'\"`":
            q, j = c, i + 1
            while j < n and code[j] != q:
                j += 2 if code[j] == "\\" else 1
            out.append(q + q); i = j + 1
        else:
            out.append(c); i += 1
    return "".join(out)


FORBIDDEN = [
    (re.compile(r"(?<![\w$.])(alert|confirm|prompt)\s*\("), "blocked dialog call"),
    (re.compile(r"\bwindow\s*\.\s*(alert|confirm|prompt|print)\s*\("), "blocked window call"),
    (re.compile(r"(?<![\w$.])print\s*\(\s*\)"), "print() = window.print"),
    (re.compile(r"\b(self|globalThis|top|parent)\s*\.\s*(alert|confirm|prompt|print)\s*\("), "blocked call"),
]
SOFT = [
    (re.compile(r"\bwindow\s*\.\s*open\s*\("), "window.open fails for most viewers; use <a href>"),
    (re.compile(r"\.download\s*=|setAttribute\(\s*['\"]download"), "script-started download is blocked"),
    (re.compile(r"\bnavigator\s*\.\s*clipboard\s*\.\s*read"), "clipboard read is blocked"),
    (re.compile(r"\bnavigator\s*\.\s*(geolocation|mediaDevices)\b"), "device APIs are blocked"),
    (re.compile(r"\bserviceWorker\b"), "service workers are blocked"),
]
STORAGE = re.compile(r"\b(localStorage|sessionStorage|indexedDB)\b")
ABS_FETCH = re.compile(r"\b(fetch|open)\s*\(\s*[`'\"](https?:)?//")
ABS_URL = re.compile(r"""[`'"]((?:https?:)?//[^`'"\s]+)""")


def scan_code(code, where):
    bare = strip_js_comments_and_strings(code)
    for rx, why in FORBIDDEN:
        for m in rx.finditer(bare):
            FAIL(f"{where}: {why}: '{m.group(0)}'")
    for rx, why in SOFT:
        if rx.search(code):
            WARN(f"{where}: {why}")
    if STORAGE.search(bare) and "try" not in bare:
        WARN(f"{where}: uses web storage without any try/catch (may throw in the artifact frame)")
    if ABS_FETCH.search(code):
        WARN(f"{where}: fetch/XHR to an absolute URL (external fetch is blocked by the artifact CSP)")
    for m in ABS_URL.finditer(code):
        url = m.group(1)
        if re.match(r"(https?:)?//(www\.)?w3\.org/", url):
            continue  # SVG / XHTML namespaces
        if re.match(r"https://svelte\.dev/e/", url):
            continue  # Svelte runtime error-message links (strings only, never fetched; I3 M-9)
        ok, u = host_ok(url)
        if not ok:
            WARN(f"{where}: absolute URL in script to non-allowed host (fine only if it is a plain link): {url}")


def main():
    site, entry, work, node = sys.argv[1:5]
    os.makedirs(work, exist_ok=True)
    path = os.path.join(site, entry)
    html = open(path, encoding="utf-8").read()
    p = Page()
    p.feed(html)
    p.close()

    # S1 syntax
    n_js = 0
    for k, (typ, src, text, line) in enumerate(p.scripts):
        where = f"{entry}:{line} <script{(' type=' + typ) if typ else ''}>"
        if src:
            check_url(src, where)
            if text.strip():
                WARN(f"{where}: script has both src and inline text (text is ignored)")
            continue
        if typ in JSON_TYPES:
            try:
                json.loads(text)
            except ValueError as e:
                FAIL(f"{where}: invalid JSON: {e}")
            continue
        if typ not in JS_TYPES:
            continue  # templates, shaders, etc.
        ext = ".mjs" if typ == "module" else ".js"
        f = os.path.join(work, f"inline_{k:02d}_line{line}{ext}")
        open(f, "w", encoding="utf-8").write(text)
        ok, err = node_check(node, f)
        n_js += 1
        if not ok:
            # map node's line numbers back to the HTML file
            FAIL(f"{where}: syntax error (script line N = html line {line}+N-1):\n      " + err.replace("\n", "\n      "))
        scan_code(text, where)
    for k, (tag, attr, code, line) in enumerate(p.handlers):
        f = os.path.join(work, f"handler_{k:02d}_line{line}.js")
        open(f, "w", encoding="utf-8").write(f"(function(event){{\n{code}\n}});\n")
        ok, err = node_check(node, f)
        n_js += 1
        if not ok:
            FAIL(f"{entry}:{line} <{tag} {attr}>: syntax error:\n      " + err.replace("\n", "\n      "))
        scan_code(code, f"{entry}:{line} <{tag} {attr}>")
    for root, _, files in os.walk(site):
        for fn in files:
            if fn.endswith((".js", ".mjs")):
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, site)
                ok, err = node_check(node, fp)
                if not ok and fn.endswith(".js"):  # maybe an ES module saved as .js
                    tmp = os.path.join(work, "mod_" + rel.replace(os.sep, "_") + ".mjs")
                    open(tmp, "w", encoding="utf-8").write(open(fp, encoding="utf-8").read())
                    ok, err2 = node_check(node, tmp)
                n_js += 1
                if not ok:
                    FAIL(f"{rel}: syntax error:\n      " + err.replace("\n", "\n      "))
                scan_code(open(fp, encoding="utf-8").read(), rel)
            elif fn.endswith(".json"):
                fp = os.path.join(root, fn)
                try:
                    json.load(open(fp, encoding="utf-8"))
                except ValueError as e:
                    FAIL(f"{os.path.relpath(fp, site)}: invalid JSON: {e}")
            elif fn.endswith(".css"):
                fp = os.path.join(root, fn)
                p.styles.append((open(fp, encoding="utf-8").read(), os.path.relpath(fp, site)))
            elif fn.lower().endswith((".avif", ".heic", ".m4a")):
                FAIL(f"{os.path.relpath(os.path.join(root, fn), site)}: format not reviewable for sharing (use JPEG/PNG/WebP, MP3/WAV, MP4/WebM)")
    oks.append(f"syntax: {n_js} JS chunks checked with node --check")

    # S2 hosts
    for rel, href, line in p.links:
        if any(r in rel for r in ("stylesheet", "preload", "modulepreload", "icon", "preconnect", "dns-prefetch")):
            if "preconnect" in rel or "dns-prefetch" in rel:
                if href.startswith(("http", "//")) and not host_ok(href.rstrip("/") + "/")[0]:
                    WARN(f"{entry}:{line} preconnect to non-allowed host {href}")
                continue
            check_url(href, f"{entry}:{line} <link rel={rel}>")
    for text, line in p.styles:
        for m in re.finditer(r"@import\s+(?:url\()?\s*['\"]?([^'\")\s;]+)", text):
            check_url(m.group(1), f"CSS @import ({line})")
        for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)", text):
            u = m.group(1).strip()
            if u.startswith(("http", "//")):
                ok, uu = host_ok(u)
                if not ok or uu.hostname not in ("fonts.gstatic.com", "cdnjs.cloudflare.com", "cdn.jsdelivr.net", "unpkg.com"):
                    FAIL(f"CSS url() ({line}): remote resource will be blocked: {u}")
    oks.append("hosts: external <script>/<link>/CSS URLs checked against allow list")

    # S4 page-level
    for line in p.downloads:
        WARN(f"{entry}:{line} <a download> is blocked in the artifact frame")
    if "viewport" not in p.meta:
        WARN("no <meta name=viewport>")
    if not p.title:
        WARN("no <title>")
    if "claude:search" not in p.meta:
        WARN('no <meta name="claude:search"> (artifact guide asks for one right after <title>)')
    if not re.match(r"\s*<!doctype html>", html, re.I):
        FAIL("file does not start with <!DOCTYPE html> (artifact server refuses it)")
    size = os.path.getsize(path)
    if size > 16 * 1024 * 1024:
        FAIL(f"{entry} is {size} bytes > 16 MiB")
    n_datauri = len(set(re.findall(r"data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]{40}", html)))
    if n_datauri > 150:
        WARN(f"{n_datauri} distinct data: URIs in {entry} (several hundred blocks external sharing)")

    for m in oks:
        print("  ok   " + m)
    for m in warns:
        print("  WARN " + m)
    for m in fails:
        print("  FAIL " + m)
    print(f"  static summary: {len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
