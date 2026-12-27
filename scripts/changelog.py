"""Builds the public changelog page (sndt.cc/changelog/) from the player changelogs in releases/vX/CHANGELOG.md, newest first.
   usage: python3 scripts/changelog.py site/changelog/index.html
   The changelogs use a small part of Markdown: '# title', '## section', '- item' (two spaces before '-' for a sub-item), **bold**, `code`
   and plain paragraphs; that is all this converts."""
import glob, html, os, re, sys, importlib.util
_spec = importlib.util.spec_from_file_location('sitechrome', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sitechrome.py'))
sc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sc)

def vkey(path):
    v = os.path.basename(os.path.dirname(path)).lstrip('v')
    return [int(x) for x in re.findall(r'\d+', v)]

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'`(.+?)`', r'<code>\1</code>', t)
    return t

ICON_FOR = [('🐞', 'bug'), ('🛠', 'wrench'), ('🔢', 'tag'), ('🛤', 'route'), ('🚇', 'strip'), ('✏', 'pencil'), ('📱', 'phone'), ('🎨', 'palette'),
            ('🚉', 'pin'), ('🔗', 'link'), ('📍', 'pin'), ('🇺', 'flag'), ('🇷', 'flag'), ('🇬', 'flag'), ('📜', 'doc'), ('🗺', 'map'), ('✋', 'layers'),
            ('📖', 'book'), ('🔤', 'type'), ('⚡', 'zap'), ('💜', 'heart'), ('🖼', 'box'), ('🏠', 'home'), ('☁', 'db')]
WORD_ICON = {'fixes': 'wrench', 'help': 'book', 'drawing': 'pencil', 'look and feel': 'palette', 'faster': 'zap'}
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\U0001F1E6-\U0001F1FF]+')

def heading(t):
    """'🛤️ Lines first (new!)' -> icon key, 'Lines first', is_new"""
    icon = next((k for e, k in ICON_FOR if t.startswith(e)), None)
    name = EMOJI.sub('', t).strip()
    new = bool(re.search(r'\(new!?\)\s*$', name, re.I))
    name = re.sub(r'\s*\(new!?\)\s*$', '', name, flags=re.I)
    return icon or WORD_ICON.get(name.lower(), 'spark'), name, new

def convert(md, vid):
    """One version's notes: an intro (text before the first '##'), then a block per '##' section with its icon."""
    out, depth, open_sec = [], 0, False
    def close(to=0):
        nonlocal depth
        while depth > to: out.append('</ul>'); depth -= 1
    def end_sec():
        nonlocal open_sec
        close()
        if open_sec: out.append('</div></div>'); open_sec = False
    for line in md.splitlines():
        if not line.strip(): close(); continue
        m = re.match(r'^(\s*)- (.*)', line)
        if m:
            want = 2 if len(m.group(1)) >= 2 else 1
            if depth < want: out.extend(['<ul>'] * (want - depth)); depth = want
            else: close(want)
            out.append(f'<li>{inline(m.group(2))}</li>'); continue
        close()
        if line.startswith('# '): continue
        if line.startswith('## '):
            end_sec()
            k, name, new = heading(line[3:].strip())
            out.append(f'<div class="cs"><span class="tile sm">{sc.ic(k)}</span><div class="cb"><h3>{inline(name)}{" <span class=\"tag new\">New</span>" if new else ""}</h3>')
            open_sec = True
        else: out.append(f'<p>{inline(line.strip())}</p>')
    end_sec()
    return '\n'.join(out)

def build(out_path, since=(1, 0)):
    """The page: every version since v1.0 as a card, newest first and open, the others closed until clicked (#v1-0-6 opens that one)."""
    files = [f for f in sorted(glob.glob('releases/v*/CHANGELOG.md'), key=vkey, reverse=True) if tuple(vkey(f)[:2]) >= since]
    if not files:
        # releases/ is gitignored: a deploy from a fresh checkout or worktree has no changelogs and would publish an empty page
        sys.exit('changelog.py: no releases/v*/CHANGELOG.md found (releases/ is gitignored; build from the main folder). Nothing written.')
    parts, side = [], []
    for n, f in enumerate(files):
        vid = 'v' + '-'.join(str(x) for x in vkey(f))
        name = os.path.basename(os.path.dirname(f))
        md = open(f, encoding='utf-8').read().strip().splitlines()
        title = md[0][2:].strip() if md and md[0].startswith('# ') else name
        sub = re.sub(r'^SNDT\s+v[\d.]+\s*(—|changelog:)?\s*', '', title, flags=re.I).strip()
        sub = re.sub(r'^\((.*)\)$', r'\1', sub)
        sub = sub[:1].upper() + sub[1:]
        latest = '<span class="tag new">Latest</span>' if n == 0 else ''
        side.append(f'<a class="ri" href="#{vid}">{html.escape(name)}</a>')
        parts.append(f'<details class="fl fold ver{" rise" if n > 2 else ""}" id="{vid}"{" open" if n == 0 else ""}><summary><span class="v">{html.escape(name)}</span>'
                     f'<span class="t"><b>{inline(sub)}</b>{latest}</span><span class="ib chev">{sc.ic("chev")}</span></summary>'
                     f'<div class="fold-b"><div class="body prose">{convert(chr(10).join(md[1:]), vid)}</div></div></details>')
    latest_name = os.path.basename(os.path.dirname(files[0]))
    page = TEMPLATE.replace('{{BODY}}', '\n'.join(parts)).replace('{{SIDE}}', '\n'.join(side)).replace('{{LATEST}}', html.escape(latest_name)).replace('{{LATESTID}}', 'v' + '-'.join(str(x) for x in vkey(files[0])))
    page = sc.fill(page, 'changelog')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    open(out_path, 'w', encoding='utf-8').write(page)
    print('wrote', out_path, len(files), 'versions')

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>SNDT changelog</title>
<meta name="description" content="Everything that changed in SNDT, version by version.">
<!--site:head--><!--/site:head-->
<style>
.ver>summary{display:flex;align-items:center;gap:14px;padding:12px 12px 12px 18px;border-radius:calc(var(--r) - 2px);transition:background .2s}
@media (hover:hover){.ver>summary:hover{background:var(--hairbg)}}
.ver[open]>summary{border-radius:calc(var(--r) - 2px) calc(var(--r) - 2px) 0 0}
.ver .v{font:22px/1 var(--font-display);letter-spacing:-.03em;min-width:108px}
.ver .t{flex:1;min-width:0;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.ver .t b{font-size:14px}
.fold-b{overflow:hidden}
.ver .body{padding:0 18px 8px}
.ver .body>p{margin:14px 0}
.cs{display:flex;gap:14px;padding:14px 0;border-top:2px solid var(--hairbg)}
.cs .tile{margin-top:2px}
.cb{flex:1;min-width:0}
.cb h3{display:flex;align-items:center;gap:10px;font:700 13px var(--font-ui);margin:6px 0 6px}
.cb ul{margin:0;padding-left:18px;font-size:15px;line-height:1.6}
.cb ul ul{margin:4px 0}
.cb p{margin:0 0 8px;font-size:15px}
.latest{display:flex;align-items:center;gap:14px;padding:14px 18px;text-decoration:none}
.latest small{display:block;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.latest b{font-size:15px}
.vers{display:flex;flex-direction:column;gap:16px}
@media (max-width:1000px){.cols>aside .rail nav{flex-direction:row;flex-wrap:wrap}.cols>aside{display:none}}
@media (max-width:640px){.ver .v{min-width:0;font-size:19px}.ver>summary{padding-left:14px}.ver .body{padding:0 14px 6px}.cs{gap:10px}}
</style>
</head>
<body>
<!--site:top--><!--/site:top-->
<main class="wrap">
<div class="phead" style="flex-direction:row;align-items:flex-end;flex-wrap:wrap;gap:24px">
<div style="flex:1;min-width:280px;display:flex;flex-direction:column;gap:18px;align-items:flex-start">
<span class="kick in">""" + sc.ic('history') + """Changelog</span>
<h1 class="hero-h in d1">What changed.</h1>
<p class="lede in d2" style="max-width:46ch">Every SNDT version since 1.0, newest first. Open a version to see what it brought.</p></div>
<a class="fl lift latest in d3" href="#{{LATESTID}}"><span class="tile red">""" + sc.ic('spark') + """</span><span><small>Latest</small><b>{{LATEST}}</b></span></a>
</div>
<div class="cols">
<aside class="in d2"><div class="fl rail" data-spy><div class="hd">""" + sc.ic('layers') + """Versions</div><nav aria-label="Versions">
{{SIDE}}
</nav></div></aside>
<div class="main vers">
{{BODY}}
</div>
</div>
</main>
<!--site:foot--><!--/site:foot-->
<script>
// a link like sndt.cc/changelog/#v1-0-6 opens that version and scrolls to it
function openHash(){const d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.tagName==='DETAILS'){d.open=true;d.classList.add('seen');d.scrollIntoView({block:'start'})}}
openHash();addEventListener('hashchange',openHash);
</script>
</body>
</html>
"""
if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'site/changelog/index.html')
