#!/usr/bin/env python3
"""dist_check.py: artifact-readiness checks on a built v2 dist/ (stdlib only, read-only).

Usage: python3 -I dist_check.py DIST_DIR

T5's tool, fixed per v2/validation/I3_G1.md I-4 (B1, 14 Dec):
  (a) the external-URL check looks only at resource tags (script/link/img/source/iframe/video/audio
      src|href|srcset) and CSS url(); plain <a href="https://..."> links are allowed (v1 s12 cites arXiv/ACL);
  (b) the binding digit lint is website/scripts/lint-digits.mjs (run by `npm run build`); the digit scan
      here is WARN-only and skips <svg>, <table> and aria-hidden content; --strict-digits was removed;
  (c) files are counted like package-artifact.mjs: favicon.*, *.map and .DS_Store are excluded.

FAIL  - more than 256 files, or a file over 16 MiB
      - any path segment starting with "_" or "."
      - any .avif file, or "image/avif" / ".avif" referenced in HTML/CSS
      - absolute own-asset URLs left in HTML/CSS/JS: "/assets/ "/data/ "/_astro/ url(/...
      - external URLs in resource tags or CSS url() (no external requests)
      - <meta name="claude:search"> missing or not the element right after <title>
      - a hard-coded data-theme on <html>; <html> not lang="en" class="no-js"
      - a <link rel=icon> that is not an inline data: URI (OV-54c)
      - any .jpg/.jpeg/.png file (D6 WebP only; I3 checklist #8)
WARN  - not exactly 3 woff2 files (D7); digits in visible text outside a fact / data-nolint element
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

fails, warns = [], []
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
SKIP_TEXT = {'script', 'style', 'noscript', 'template', 'title', 'svg', 'table'}
EXCLUDE = [re.compile(r'^favicon\.'), re.compile(r'\.map$'), re.compile(r'(^|/)\.DS_Store$')]
RESOURCE_EXT = re.compile(
    r'''<(script|link|img|source|iframe|video|audio)\b[^>]*\s(?:src|href|srcset)\s*=\s*["'](?:https?:)?//''', re.I)
CSS_EXT = re.compile(r'''url\(\s*["']?(?:https?:)?//''', re.I)


class Digits(HTMLParser):
    """Collect visible text that contains digits, outside [data-fact] / [data-nolint] / skipped tags."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.hits = [], []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        exempt = tag in SKIP_TEXT or 'data-fact' in a or 'data-nolint' in a or 'data-datum' in a or a.get('aria-hidden') == 'true'
        self.stack.append((tag, exempt))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if any(e for _, e in self.stack):
            return
        t = data.strip()
        if re.search(r'\d', t):
            self.hits.append(t[:80])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print(__doc__)
        return 2
    dist = Path(args[0]).resolve()
    files = sorted(p for p in dist.rglob('*') if p.is_file()
                   and not any(rx.search(p.relative_to(dist).as_posix()) for rx in EXCLUDE))
    if len(files) > 256:
        fails.append(f'{len(files)} files > 256')
    for p in files:
        rel = p.relative_to(dist).as_posix()
        if p.stat().st_size > 16 * 1024 * 1024:
            fails.append(f'{rel}: over 16 MiB')
        if any(seg.startswith(('_', '.')) for seg in rel.split('/')):
            fails.append(f'{rel}: path segment starts with "_" or "."')
        if p.suffix.lower() == '.avif':
            fails.append(f'{rel}: AVIF file (blocks sharing outside the org)')
        if p.suffix.lower() in ('.jpg', '.jpeg', '.png'):
            fails.append(f'{rel}: {p.suffix} image (D6: WebP only; an unprocessed drawing import, X1 §3.8)')
        if p.suffix in ('.html', '.css', '.js', '.mjs'):
            s = p.read_text(encoding='utf-8', errors='replace')
            for m in re.finditer(r'''["'(=]\s*/(assets|data|_astro|img|fonts)/''', s):
                fails.append(f'{rel}: absolute own URL "{s[m.start():m.end() + 30]}"')
                break
            if p.suffix != '.js' and re.search(r'image/avif|\.avif\b', s):
                fails.append(f'{rel}: references AVIF')
            if p.suffix == '.html':
                m = RESOURCE_EXT.search(s)
                if m:
                    fails.append(f'{rel}: external resource near "{s[m.start():m.start() + 80]}"')
            if p.suffix in ('.html', '.css'):
                m = CSS_EXT.search(s)
                if m:
                    fails.append(f'{rel}: external CSS url() near "{s[m.start():m.start() + 60]}"')
    woff = [p for p in files if p.suffix == '.woff2']
    if len(woff) != 3:
        warns.append(f'{len(woff)} woff2 files (D7 expects 3: Inter latin, Inter greek, Newsreader italic)')
    idx = dist / 'index.html'
    if idx.exists():
        h = idx.read_text(encoding='utf-8')
        if not re.search(r'</title>\s*<meta\s+name="claude:search"', h):
            fails.append('index.html: <meta name="claude:search"> is not right after <title>')
        html_tag = re.search(r'<html\b[^>]*>', h, re.I)
        if html_tag and 'data-theme=' in html_tag.group(0):
            fails.append('index.html: <html> hard-codes data-theme')
        if not html_tag or not re.search(r'lang="en"', html_tag.group(0)) or not re.search(r'class="no-js"', html_tag.group(0)):
            fails.append(f'index.html: expected <html lang="en" class="no-js">, got {html_tag.group(0) if html_tag else None}')
        if re.search(r'<link\b(?=[^>]*rel="[^"]*\bicon\b)(?![^>]*href="data:)', h, re.I):
            fails.append('index.html: <link rel=icon> must be an inline data: URI')
        d = Digits()
        d.feed(h)
        for t in d.hits[:15]:
            warns.append(f'digit outside a fact (lint-digits.mjs is binding): "{t}"')
        if len(d.hits) > 15:
            warns.append(f'... {len(d.hits) - 15} more digit hit(s)')
    else:
        fails.append('no index.html')
    print(f'dist_check: {dist}  ({len(files)} files, {sum(p.stat().st_size for p in files) / 1024:.0f} KB)')
    for w in warns:
        print('WARN ', w)
    for f in fails:
        print('FAIL ', f)
    print('== dist_check ' + ('FAIL' if fails else 'PASS'))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
