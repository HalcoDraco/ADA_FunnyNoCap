#!/usr/bin/env python3
"""build.py — assemble site/dist/ from site/src (owner: B1). Python stdlib only.

    python3 site/build.py            # build site/dist/
    python3 site/build.py --inline   # also embed the data JSON in the page (no fetch)
    python3 site/build.py --lint-warn  # downgrade digit-lint and CSS-scope failures to warnings

Does (design.md §3-4, §7; validation/W3_G2.md B1/B2, I4-I8, build rules 1-5):
- base.html + scenes s00..s12 (html/css/js) in order; CSS inlined; one <script> per scene,
  each wrapped in { try { } catch } and checked with `node --check`.
- {{id}} -> <span class="fact" data-fact="id" tabindex="-1">display</span> in text;
  {{id|raw}} -> escaped display (attributes, <title>, SVG <text>, ...). Unknown id or an id
  without a display string FAILS; a bare {{id}} inside a tag or raw-text element FAILS.
- Build macros: {{@alt:636}} (alt text of a drawing), {{@sources}} (this scene's source list,
  auto-appended at the scene end if absent), {{@facts_table}} (scene 12 provenance index).
- Lints scene HTML for hand-typed digits in text and in alt/aria-label/title attributes
  (escape hatch: data-nolint on an element). Checks scene CSS selectors start with #sNN.
- Emits the used facts inline as <script type="application/json" id="cw-facts">.
- Copies used images to dist/img (adds width/height to <img src="img/..."> when missing) and
  the trimmed data named in CW.data('...') to dist/data via tools/trim_data.py.
- Missing scene files are fine: a placeholder section is rendered.
"""
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent
W = SITE.parent
SRC = SITE / 'src'
SCN = SRC / 'scenes'
DIST = SITE / 'dist'
ASSETS = W / 'assets'
NODE = '/opt/homebrew/bin/node'
SCENES = [f's{n:02d}' for n in range(13)]

sys.path.insert(0, str(SITE / 'tools'))
import trim_data  # noqa: E402

ARGS = set(sys.argv[1:])
INLINE = '--inline' in ARGS
LINT_WARN = '--lint-warn' in ARGS
NO_MIN = '--no-min' in ARGS

errors, warns = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warns.append(msg)


FACTS = json.loads((W / 'facts.json').read_text(encoding='utf-8'))
DRAWINGS = trim_data.t_drawings()

PH = re.compile(r'\{\{([A-Za-z0-9_]+)(\|raw)?\}\}')
MACRO = re.compile(r'\{\{@([a-z_]+)(?::([A-Za-z0-9_]+))?\}\}')
RAWTEXT = re.compile(r'<(/?)(script|style|title|textarea|text|tspan|textPath|option)\b', re.I)


# ------------------------------------------------------------------ helpers

def esc(s):
    return html.escape(str(s), quote=True)


def context(src, pos):
    """'tag' if pos is inside a tag/comment, a raw-text element name, or None (plain text)."""
    lt, gt = src.rfind('<', 0, pos), src.rfind('>', 0, pos)
    if lt > gt:
        return 'tag'
    if src.rfind('<!--', 0, pos) > src.rfind('-->', 0, pos):
        return 'comment'
    stack = []
    for m in RAWTEXT.finditer(src, 0, pos):
        name = m.group(2).lower()
        if m.group(1):
            if name in stack:
                while stack and stack.pop() != name:
                    pass
        else:
            # self-closing <text .../> is not an open element
            end = src.find('>', m.end())
            if end != -1 and src[end - 1] == '/':
                continue
            stack.append(name)
    return stack[-1] if stack else None


def fact_display(fid, where):
    f = FACTS.get(fid)
    if f is None:
        err(f'{where}: unknown fact id {{{{{fid}}}}}')
        return None
    if not f.get('display'):
        err(f'{where}: fact {fid!r} has no display string (ask B1 via NOTES.md)')
        return None
    return f['display']


def substitute(src, where, used):
    """Replace fact placeholders. used: dict id -> True (in order)."""
    out, last = [], 0
    for m in PH.finditer(src):
        fid, raw = m.group(1), bool(m.group(2))
        disp = fact_display(fid, where)
        out.append(src[last:m.start()])
        last = m.end()
        if disp is None:
            out.append('?')
            continue
        used.setdefault(fid, True)
        ctx = context(src, m.start())
        if raw:
            out.append(esc(disp))
        elif ctx is None:
            out.append(f'<span class="fact" data-fact="{esc(fid)}" tabindex="-1">{esc(disp)}</span>')
        else:
            err(f'{where}: {{{{{fid}}}}} sits inside a {ctx}; use {{{{{fid}|raw}}}} there')
            out.append(esc(disp))
    out.append(src[last:])
    return ''.join(out)


# --------------------------------------------------------------- digit lint

LINT_ALLOW = [
    re.compile(r'et al\.?\s*\(\d{4}\)'),       # citations: Hessel et al. (2023)
    re.compile(r'\bSmolLM2\b'),
    re.compile(r'\bMiniLM(-L\d+)?\b'),
    re.compile(r'\b[Ss]\d\d\b'),               # scene ids in prose notes
    re.compile(r'&#x?[0-9a-fA-F]+;'),          # numeric entities
]
LINT_ATTRS = ('alt', 'aria-label', 'title', 'aria-description', 'placeholder', 'aria-valuetext')


def strip_nolint(src):
    # remove elements carrying data-nolint (non-nested same-tag elements)
    prev = None
    while prev != src:
        prev = src
        src = re.sub(r'<([A-Za-z][\w-]*)\b[^>]*\bdata-nolint\b[^>]*>.*?</\1\s*>', ' ', src, flags=re.S)
        src = re.sub(r'<[A-Za-z][\w-]*\b[^>]*\bdata-nolint\b[^>]*/>', ' ', src)
    return src


def lint_digits(src, where):
    s = PH.sub(' ', src)
    s = MACRO.sub(' ', s)
    s = re.sub(r'<!--.*?-->', ' ', s, flags=re.S)
    s = re.sub(r'<(script|style)\b.*?</\1\s*>', ' ', s, flags=re.S | re.I)
    s = strip_nolint(s)
    hits = []
    # attributes
    for m in re.finditer(r'<[A-Za-z][^>]*>', s):
        for a in re.finditer(r'\b(' + '|'.join(LINT_ATTRS) + r')\s*=\s*("([^"]*)"|\'([^\']*)\')', m.group(0)):
            val = html.unescape(a.group(3) if a.group(3) is not None else a.group(4))
            for pat in LINT_ALLOW:
                val = pat.sub(' ', val)
            if re.search(r'\d', val):
                hits.append(f'{a.group(1)}="{val.strip()[:60]}"')
    # text nodes
    text = re.sub(r'<[^>]*>', '\n', s)
    for pat in LINT_ALLOW:
        text = pat.sub(' ', text)
    text = html.unescape(text)
    for line in text.split('\n'):
        if re.search(r'\d', line):
            hits.append(line.strip()[:80])
    for h in hits:
        (warn if LINT_WARN else err)(f'{where}: hand-typed digit in prose: {h!r} '
                                     f'(use a {{{{fact}}}} placeholder, or data-nolint for non-data numbers)')


# ---------------------------------------------------------------- CSS scope

def check_css_scope(css, sid, where):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    i, n, depth_kind = 0, len(css), []
    buf = ''
    while i < n:
        c = css[i]
        if c == '{':
            head = buf.strip()
            buf = ''
            if head.startswith('@'):
                kw = head.split()[0].lower()
                if kw in ('@media', '@supports', '@container', '@layer'):
                    depth_kind.append('group')
                elif kw.endswith('keyframes'):
                    name = head.split()[1] if len(head.split()) > 1 else ''
                    if not name.startswith(sid):
                        (warn if LINT_WARN else err)(f'{where}: @keyframes {name!r} must start with {sid}-')
                    depth_kind.append('skip')
                else:
                    (warn if LINT_WARN else err)(f'{where}: at-rule {kw} not allowed in scene CSS')
                    depth_kind.append('skip')
            elif depth_kind and depth_kind[-1] == 'skip':
                depth_kind.append('skip')
            elif depth_kind and depth_kind[-1] == 'rule':
                for sel in head.split(','):       # CSS nesting inside a scoped rule
                    sel = sel.strip()
                    if not (sel.startswith('&') or re.match(r'^#' + sid + r'(?![\w-])', sel)):
                        (warn if LINT_WARN else err)(f'{where}: nested selector {sel!r} should start with &')
                depth_kind.append('rule')
            else:
                for sel in head.split(','):
                    sel = sel.strip()
                    if not re.match(r'^#' + sid + r'(?![\w-])', sel):
                        (warn if LINT_WARN else err)(f'{where}: selector {sel!r} is not scoped with #{sid}')
                depth_kind.append('rule')
        elif c == '}':
            if depth_kind:
                depth_kind.pop()
            buf = ''
        elif c == ';':
            if buf.strip().startswith('@import'):
                err(f'{where}: @import not allowed')
            buf = ''
        else:
            buf += c
        i += 1


# ---------------------------------------------------------------- JS checks

def node_check(code, where):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as t:
        t.write(code)
        path = t.name
    try:
        r = subprocess.run([NODE, '--check', path], capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            msg = (r.stderr or r.stdout).strip().replace(path, where)
            err(f'{where}: node --check failed:\n{msg}')
    except FileNotFoundError:
        warn(f'node not found at {NODE}; JS syntax not checked')
    finally:
        Path(path).unlink(missing_ok=True)


def minify_js(code, where):
    """Whitespace/comment minifier via tools/minjs.mjs (token-checked). Falls back to the original."""
    if NO_MIN:
        return code
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / 'in.js', Path(d) / 'out.js'
        a.write_text(code, encoding='utf-8')
        try:
            r = subprocess.run([NODE, '--expose-internals', str(SITE / 'tools' / 'minjs.mjs'), str(a), str(b)],
                               capture_output=True, text=True, timeout=60)
        except FileNotFoundError:
            return code
        if r.returncode != 0 or not b.exists():
            warn(f'{where}: not minified ({(r.stderr or r.stdout).strip()[:120]})')
            return code
        return b.read_text(encoding='utf-8')


def minify_css(css):
    """Strip comments and spare whitespace outside string literals."""
    if NO_MIN:
        return css
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    parts = re.split(r'("(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')', css)
    for k in range(0, len(parts), 2):              # even = outside strings
        t = re.sub(r'\s+', ' ', parts[k])
        t = re.sub(r'\s*([{};])\s*', r'\1', t)
        t = re.sub(r':\s+', ':', t)
        t = re.sub(r',\s+', ',', t)
        parts[k] = t
    return ''.join(parts).replace(';}', '}').strip()


JS_FACT = re.compile(r'''CW\.fact(?:El)?\(\s*['"]([A-Za-z0-9_]+)['"]''')
JS_DATA = re.compile(r'''CW\.data\(\s*['"]([A-Za-z0-9_]+)['"]''')
IMG_REF = re.compile(r'''\bimg/(?:uniform/|extra/)?[A-Za-z0-9_.-]+\.(?:jpe?g|png|webp|gif)''')


# ---------------------------------------------------------------- story headlines (placeholders)

def story_headlines():
    try:
        text = (W / 'story.md').read_text(encoding='utf-8')
    except OSError:
        return {}
    out = {}
    for m in re.finditer(r'^## Scene (\d+) · (.*?)$\n(.*?)(?=^## |\Z)', text, flags=re.M | re.S):
        n = int(m.group(1))
        h = re.search(r'\*\*\(a\) Headline\*\*\s*\n> (.+)', m.group(3))
        out[f's{n:02d}'] = (m.group(2).strip(), h.group(1).strip() if h else m.group(2).strip())
    return out


# ---------------------------------------------------------------- main

def sources_html(sid, ids):
    if not ids:
        return ''
    items = []
    for fid in ids:
        f = FACTS[fid]
        ph = ' <span class="badge badge--ph">post hoc</span>' if f.get('post_hoc') else ''
        items.append(f'<li><b>{esc(f["display"])}</b>: {esc(f["label"])} ({esc(f["source_file"])}).{ph}</li>')
    return (f'<details class="cw-sources wrap"><summary>Sources for this section ({len(ids)})</summary>'
            f'<ul>{"".join(items)}</ul><p><a href="#s12-index">Exact locations and branches: the index in Sources</a></p></details>')


def facts_table(order, used_in, labels):
    rows = []
    for fid in order:
        f = FACTS[fid]
        where = ', '.join(labels.get(s, s) for s in used_in[fid] if s != 'base') or 'page header'
        ph = '<span class="badge badge--ph">post hoc</span>' if f.get('post_hoc') else ''
        rows.append(
            f'<tr id="f-{esc(fid)}"><td><button class="fact" data-fact="{esc(fid)}">{esc(f["display"])}</button></td>'
            f'<td><span class="fl">{esc(f["label"])}</span>'
            + (f'<br><small class="fc">Caveat: {esc(f["caveat"])}</small>' if f.get('caveat') else '') + '</td>'
            f'<td><span class="fs">{esc(f["source_file"])}</span><br><small class="fw">{esc(f["locator"])}</small></td>'
            f'<td><small class="fb">{esc(f["branch"])}</small></td>'
            f'<td>{ph}</td>'
            f'<td>{esc(where)}</td></tr>')
    return ('<div class="scroll"><table class="table stack cw-facts-table">'
            '<caption class="sr-only">Every number on this page with its source</caption>'
            '<thead><tr><th scope="col">Number</th><th scope="col">What it is</th><th scope="col">Source and location</th>'
            '<th scope="col">Branch</th><th scope="col">Status</th><th scope="col">Used in</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def main():
    base_html = (SRC / 'base.html').read_text(encoding='utf-8')
    base_css = (SRC / 'base.css').read_text(encoding='utf-8')
    base_js = (SRC / 'base.js').read_text(encoding='utf-8')
    heads = story_headlines()
    labels = dict(re.findall(r'<a href="#(s\d\d)">([^<]+)</a>', base_html))

    used_in = {}     # fid -> [scene ids]
    order = []       # fids in first-use order

    def note_used(sid, ids):
        for fid in ids:
            if fid not in used_in:
                used_in[fid] = []
                order.append(fid)
            if sid not in used_in[fid]:
                used_in[fid].append(sid)

    def macros(src, where):
        def rep(m):
            name, arg = m.group(1), m.group(2)
            if name == 'alt':
                d = DRAWINGS.get(arg or '')
                if not d or not d.get('alt'):
                    err(f'{where}: no alt text for drawing {arg!r}')
                    return ''
                return esc(d['alt'])
            if name in ('sources', 'facts_table'):
                return m.group(0)  # resolved later
            err(f'{where}: unknown macro {m.group(0)}')
            return ''
        return MACRO.sub(rep, src)

    # ---- scenes
    scene_parts, css_parts, js_parts = [], [], []
    data_names, js_text_all = set(), ''
    present = []
    for sid in SCENES:
        h, c, j = (SCN / f'{sid}.html', SCN / f'{sid}.css', SCN / f'{sid}.js')
        used = {}
        if h.exists():
            present.append(sid)
            src = h.read_text(encoding='utf-8')
            if re.search(r'<section\b[^>]*\bid="' + sid + '"', src):
                err(f'{sid}.html: do not write the <section id="{sid}"> wrapper; build.py adds it')
            lint_digits(src, f'{sid}.html')
            src = macros(src, f'{sid}.html')
            src = substitute(src, f'{sid}.html', used)
            ph = False
        else:
            title, headline = heads.get(sid, (sid, sid))
            src = (f'<div class="wrap"><h2 id="{sid}-title">{headline}</h2>'
                   f'<p class="ph-note">Scene in progress: {esc(title)}.</p></div>')
            src = substitute(src, f'{sid} placeholder', used)
            ph = True
        js_ids = []
        if j.exists():
            code = j.read_text(encoding='utf-8')
            if re.search(r'</script', code, re.I):
                err(f'{sid}.js: contains "</script"; split the string')
            for fid in JS_FACT.findall(code):
                if fact_display(fid, f'{sid}.js CW.fact') is not None:
                    js_ids.append(fid)
            for dn in JS_DATA.findall(code):
                if dn not in trim_data.TRIMS:
                    err(f'{sid}.js: CW.data({dn!r}) is not a known data file; known: {", ".join(sorted(trim_data.TRIMS))}')
                else:
                    data_names.add(dn)
            wrapped = (f'/* {sid} */\n{{\ntry {{\n{minify_js(code, sid + ".js")}\n}} catch (e) {{ console.error("[{sid}]", e); }}\n}}\n')
            node_check(wrapped, f'{sid}.js')
            js_parts.append((sid, wrapped))
            js_text_all += code + '\n'
        if c.exists():
            css = c.read_text(encoding='utf-8')
            check_css_scope(css, sid, f'{sid}.css')
            css_parts.append(minify_css(css))
        ids_html = list(used)
        note_used(sid, ids_html + [i for i in js_ids if i not in used])
        # sources list (only facts shown in the HTML) + facts table for s12
        src_list = '' if '{{@facts_table}}' in src else sources_html(sid, ids_html)
        if '{{@sources}}' in src:
            src = src.replace('{{@sources}}', src_list)
            src_list = ''
        scene_parts.append([sid, src, src_list, ph])

    # ---- base (header, nav, footer)
    base_used = {}
    base_html = macros(base_html, 'base.html')
    base_html = substitute(base_html, 'base.html', base_used)
    note_used('base', list(base_used))

    # ---- s12 facts table needs the complete list
    sections = []
    for i, (sid, src, src_list, ph) in enumerate(scene_parts):
        if '{{@facts_table}}' in src:
            src = src.replace('{{@facts_table}}', facts_table(order, used_in, labels))
        lab = f' aria-labelledby="{sid}-title"' if f'id="{sid}-title"' in src else ''
        cls = 'scene scene--placeholder' if ph else 'scene'
        sec = f'<section id="{sid}" class="{cls}" data-scene="{sid}"{lab}>\n{src}\n{src_list}\n</section>'
        if i:
            sections.append('<div class="girder-wrap" aria-hidden="true"><div class="girder"></div></div>')
        sections.append(sec)
    scenes_html = '\n'.join(sections)

    # ---- facts json
    keep = ('display', 'value', 'unit', 'post_hoc')   # provenance text: s12 table rows; scenes: found in the DOM
    fmin = {}
    for fid in order:
        f = FACTS[fid]
        rec = {k: f[k] for k in keep if f.get(k) not in (None, '')}
        if isinstance(rec.get('value'), (list, dict)):
            rec.pop('value')
        fmin[fid] = rec
    facts_json = json.dumps(fmin, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    facts_tag = f'<script type="application/json" id="cw-facts">{facts_json}</script>'

    # ---- scripts
    node_check(base_js, 'base.js')
    base_js = minify_js(base_js, 'base.js')
    node_check(base_js, 'base.js (minified)')
    scripts = [f'<script data-scene="base">\n{base_js}\n</script>']
    for sid, code in js_parts:
        scripts.append(f'<script data-scene="{sid}">\n{code}</script>')

    # ---- data
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / 'data').mkdir(parents=True)
    sizes = trim_data.trim(sorted(data_names), DIST / 'data') if data_names else {}
    inline_data = ''
    if INLINE and data_names:
        blobs = []
        for dn in sorted(data_names):
            t = (DIST / 'data' / f'{dn}.json').read_text(encoding='utf-8').replace('</', '<\\/')
            blobs.append(f'<script type="application/json" id="d-{dn}">{t}</script>')
        inline_data = '\n'.join(blobs)

    # ---- assemble
    page = base_html
    page = page.replace('<!--@CSS-->', minify_css(base_css) + '\n' + '\n'.join(css_parts))
    page = page.replace('<!--@SCENES-->', scenes_html)
    page = page.replace('<!--@FACTS-->', facts_tag + ('\n' + inline_data if inline_data else ''))
    page = page.replace('<!--@SCRIPTS-->', '\n'.join(scripts))

    # leftovers (ignore script bodies)
    no_scripts = re.sub(r'<script\b.*?</script>', '', page, flags=re.S | re.I)
    for m in re.finditer(r'\{\{[^}]*\}\}', no_scripts):
        err(f'leftover placeholder after substitution: {m.group(0)}')

    # ---- images: collect refs from html, js and shipped data (not drawings.json)
    refs = set(IMG_REF.findall(no_scripts)) | set(IMG_REF.findall(js_text_all))
    for dn in data_names:
        if dn != 'drawings':
            refs |= set(IMG_REF.findall((DIST / 'data' / f'{dn}.json').read_text(encoding='utf-8')))
    if re.search(r'''img/uniform/['"`]|img/uniform/\$\{''', js_text_all) or 'drawings' in data_names:
        # 636 ships as img/cartoon_636.jpg (W3 I7, G3 M-4); its 480px copy is only copied if named literally
        refs |= {f'img/uniform/{p.name}' for p in (ASSETS / 'img' / 'uniform').glob('*.jpg') if p.stem != '636'}
    img_bytes = 0
    dims = {}
    for r in sorted(refs):
        srcp = ASSETS / r
        if not srcp.exists():
            err(f'image {r} is referenced but {srcp.relative_to(W)} does not exist')
            continue
        dst = DIST / r
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(srcp, dst)
        img_bytes += srcp.stat().st_size
        try:
            dims[r] = trim_data.jpeg_size(srcp)
        except Exception:
            pass

    def add_wh(m):
        tag = m.group(0)
        s = re.search(r'\bsrc="(img/[^"]+)"', tag)
        if not s or re.search(r'\bwidth=', tag) or s.group(1) not in dims:
            return tag
        w, h = dims[s.group(1)]
        return tag[:-1].rstrip('/').rstrip() + f' width="{w}" height="{h}">'
    page = re.sub(r'<img\b[^>]*>', add_wh, page)
    for m in re.finditer(r'<img\b[^>]*>', page):
        tag = m.group(0)
        if 'loading=' not in tag and 'fetchpriority' not in tag:
            warn(f'<img> without loading="lazy": {tag[:90]}')

    (DIST / 'index.html').write_text(page, encoding='utf-8')
    # manifest: every shipped file with its size (rewritten on every build)
    files = sorted(p for p in DIST.rglob('*') if p.is_file() and p.name != 'MANIFEST.txt')
    lines = [f'{p.stat().st_size:>9}  {p.relative_to(DIST).as_posix()}' for p in files]
    total = sum(p.stat().st_size for p in files)
    (DIST / 'MANIFEST.txt').write_text(
        '# site/dist manifest: bytes  path (written by build.py)\n' + '\n'.join(lines) +
        f'\n{total:>9}  TOTAL ({len(files)} files)\n', encoding='utf-8')

    # ---- report
    html_kb = len(page.encode('utf-8')) / 1024
    data_kb = sum(sizes.values()) / 1024
    img_kb = img_bytes / 1024
    if html_kb > 250:
        warn(f'index.html is {html_kb:.0f} KB (budget 250 KB)')
    if data_kb > 700:
        warn(f'data is {data_kb:.0f} KB (budget 700 KB)')
    if img_kb > 1200:
        warn(f'images are {img_kb:.0f} KB (budget 1200 KB)')
    missing = [s for s in SCENES if s not in present]
    print(f'scenes built: {", ".join(present) or "none"}; placeholders: {", ".join(missing) or "none"}')
    print(f'facts used: {len(order)}; data: {", ".join(sorted(data_names)) or "none"}')
    print(f'weights: html {html_kb:.0f} KB, data {data_kb:.0f} KB, images {img_kb:.0f} KB ({len(refs)} files)')
    for w_ in warns:
        print('WARN ', w_)
    for e in errors:
        print('FAIL ', e)
    if errors:
        print(f'== build FAILED ({len(errors)} error(s)); dist/ written for inspection')
        return 1
    print(f'== build OK -> {DIST.relative_to(W)}/index.html')
    return 0


if __name__ == '__main__':
    sys.exit(main())
