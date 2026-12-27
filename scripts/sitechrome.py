"""The website's shared parts: head lines, top bar, phone menu and footer, written into every page between markers
   (<!--site:head-->…<!--/site:head-->, <!--site:top:PAGE-->…<!--/site:top-->, <!--site:foot-->…<!--/site:foot-->).
   usage: python3 scripts/sitechrome.py        (updates src/landing.html, src/handbook.html, site/privacy, site/terms, site/trains)
   scripts/changelog.py imports it for the changelog page. Styles: site/site.css, behaviour: site/site.js."""
import glob, os, re, sys

ICONS = {
 'home': 'M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z',
 'book': 'M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3zM5 17a3 3 0 0 1 3-3h11',
 'history': 'M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 7v5l3 3',
 'train': 'M7 3h10a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3zM4 11h16M8 18l-2 3M16 18l2 3M8.5 14.5h.01M15.5 14.5h.01',
 'moon': 'M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z',
 'sun': 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4',
 'globe': 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18',
 'arrow': 'M5 12h14M13 6l6 6-6 6',
 'back': 'M19 12H5M11 6l-6 6 6 6',
 'ext': 'M7 17L17 7M9 7h8v8',
 'shield': 'M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6zM8.5 12l2.5 2.5 4.5-5',
 'doc': 'M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6',
 'check': 'M5 12l4.5 4.5L19 7',
 'lock': 'M6 11h12v10H6zM8 11V8a4 4 0 0 1 8 0v3',
 'eyeoff': 'M3 3l18 18M10.6 6.1A9.8 9.8 0 0 1 12 6c6 0 9.5 6 9.5 6a17 17 0 0 1-3 3.6M6.6 6.6C4 8.3 2.5 12 2.5 12S6 18 12 18c1.6 0 3-.4 4.3-1',
 'user': 'M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4 21a8 8 0 0 1 16 0',
 'trash': 'M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14',
 'link': 'M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1',
 'db': 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3',
 'film': 'M3 5h18v14H3zM7 5v14M17 5v14M3 9h4M3 15h4M17 9h4M17 15h4',
 'route': 'M4 19h4l8-14h4M6 19a2 2 0 1 0 0 .01M18 5a2 2 0 1 0 0 .01',
 'strip': 'M3 12h18M6 9v6M12 9v6M18 9v6',
 'palette': 'M12 3a9 9 0 1 0 0 18c1.4 0 2-1 2-2s-1-1.5-1-2.5S14 14 15.5 14H18a3 3 0 0 0 3-3c0-4.4-4-8-9-8zM7.5 11h.01M10 7.5h.01M15 7.5h.01',
 'download': 'M12 4v11M7 10l5 5 5-5M5 20h14',
 'users': 'M9 4.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7zM2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6',
 'phone': 'M8 2h8a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM11 18h2',
 'code': 'M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16',
 'chat': 'M4 5h16v11H9l-5 4z',
 'heart': 'M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6-8 11-8 11z',
 'translate': 'M4 5h8M8 3v2M6 5c0 4 3 7 6 8M10 5c0 3-3 7-6 8M13 21l4-9 4 9M14.5 18h5',
 'search': 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4',
 'chev': 'M6 9l6 6 6-6',
 'zap': 'M13 2L4 14h7l-1 8 9-12h-7z',
 'wrench': 'M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z',
 'spark': 'M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z',
 'pencil': 'M4 20l4-1 11-11-3-3L5 16zM14 6l3 3',
 'grid': 'M4 4h16v16H4zM4 9.3h16M4 14.6h16M9.3 4v16M14.6 4v16',
 'pad': 'M6 8h12a4 4 0 0 1 4 4v2a3 3 0 0 1-5.4 1.8L15 14H9l-1.6 1.8A3 3 0 0 1 2 14v-2a4 4 0 0 1 4-4zM7 10.5v3M5.5 12h3M16 11.5h.01M18 13.5h.01',
 'layers': 'M12 3l9 5-9 5-9-5zM3 13l9 5 9-5',
 'wifi': 'M2 8.5a15 15 0 0 1 20 0M5 12a10 10 0 0 1 14 0M8.5 15.5a5 5 0 0 1 7 0M12 19h.01',
 'free': 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM8 12l3 3 5-6',
 'tag': 'M3 12V4h8l10 10-8 8zM7.5 7.5h.01',
 'menu': 'M4 6h16M4 12h16M4 18h16',
 'play': 'M7 4l13 8-13 8z',
 'drop': 'M12 3s7 7 7 12a7 7 0 0 1-14 0c0-5 7-12 7-12z',
 'type': 'M4 7V4h16v3M12 4v16M8 20h8',
 'pin': 'M12 21s-7-6.4-7-12a7 7 0 0 1 14 0c0 5.6-7 12-7 12zM12 7a2 2 0 1 0 0 4 2 2 0 0 0 0-4z',
 'flag': 'M5 21V4M5 4h12l-2 4 2 4H5',
 'box': 'M4 7l8-4 8 4v10l-8 4-8-4zM4 7l8 4 8-4M12 11v10',
 'eye': 'M2.5 12S6 6 12 6s9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6zM12 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z',
 'map': 'M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14',
 'share': 'M12 3v12M7 8l5-5 5 5M5 14v6h14v-6',
 'bug': 'M8 8h8v7a4 4 0 0 1-8 0zM9 4l1.5 2M15 4l-1.5 2M4 11h4M16 11h4M4 17l4-1M20 17l-4-1',
}

def ic(k, cls='i'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[k]}"/></svg>'

MARK = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" fill="var(--ink)"/>'
        '<path d="M5 21H12L20 13H28" fill="none" stroke="var(--paper)" stroke-width="3.2"/><path d="M5 17V25" stroke="var(--paper)" stroke-width="3.2"/>'
        '<path d="M19 3V29" fill="none" stroke="var(--accent)" stroke-width="3.2"/><circle cx="19" cy="14" r="3.7" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.8"/></svg>')

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23232322'/%3E"
           "%3Cpath d='M5 21H12L20 13H28' fill='none' stroke='%23efede7' stroke-width='3.2'/%3E%3Cpath d='M5 17V25' stroke='%23efede7' stroke-width='3.2'/%3E"
           "%3Cpath d='M19 3V29' fill='none' stroke='%23e61919' stroke-width='3.2'/%3E%3Ccircle cx='19' cy='14' r='3.7' fill='%23efede7' stroke='%23232322' stroke-width='1.8'/%3E%3C/svg%3E")

HEAD = f"""<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Figtree:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/site.css">
<meta name="theme-color" content="#efede7" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1c1c1b" media="(prefers-color-scheme: dark)">
<script>try{{var t=localStorage.getItem('sndt:theme')==='dark'?'dark':'light',r=document.documentElement;r.dataset.theme=t;if(t==='dark')r.setAttribute('data-dark','')}}catch(e){{}}</script>
<script src="/site.js" defer></script>"""

NAV = [('home', 'Home', '/'), ('book', 'Handbook', '/handbook/'), ('history', 'Changelog', '/changelog/'), ('train', 'Trains', '/trains/')]

def topbar(cur, extra=''):
    def links(cls):
        return ''.join(f'<a class="{cls}" href="{h}"{" aria-current=\"page\"" if k == cur else ""}>{ic(i)}<span>{n}</span></a>' for i, n, h in NAV for k in [n.lower()])
    return (f'<header class="tb"><div class="wrap tbi"><a class="fl logo in" href="/" aria-label="SNDT home page" title="Home page">{MARK}<span class="wm" aria-hidden="true">SNDT</span></a>'
            f'<nav class="fl navp in d1" aria-label="Site">{links("nl")}</nav>{extra}<div class="sp"></div>'
            f'<div class="fl acts in d2"><button class="ib" id="themeBtn" type="button" aria-label="Dark mode" aria-pressed="false" title="Light or dark">'
            f'{ic("moon", "i moon")}{ic("sun", "i sun")}</button>'
            f'<button class="ib menu-b" id="menuBtn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="mnav">{ic("menu")}</button>'
            f'<a class="btn red" id="openApp" href="/app/" aria-label="Open the editor"><span>Open the editor</span>{ic("arrow", "i go")}</a></div></div></header>'
            f'<nav class="fl mnav" id="mnav" aria-label="Site">{links("nl")}</nav>')

def latest_version():
    try:
        root = os.path.join(os.path.dirname(__file__), '..', 'releases')
        vs = [os.path.basename(p) for p in glob.glob(os.path.join(root, 'v*')) if os.path.exists(os.path.join(p, 'CHANGELOG.md'))]
        vs.sort(key=lambda v: [int(x) for x in re.findall(r'\d+', v)])
        return vs[-1] if vs else ''
    except Exception:
        return ''

def footer():
    L = [('shield', 'Privacy', '/privacy'), ('doc', 'Terms', '/terms'), ('chat', 'Discord', 'https://discord.gg/jTycUK7Uvs'),
         ('code', 'GitHub', 'https://github.com/spectravv/SNDT'), ('translate', 'Translate', 'https://crowdin.com/project/sndt-cc'), ('heart', 'Ko-fi', 'https://ko-fi.com/spectra_vv')]
    a = ''.join(f'<a href="{h}"{" rel=\"noopener\"" if h.startswith("http") else ""}>{ic(i)}{n}</a>' for i, n, h in L)
    v = latest_version()
    return (f'<div class="wrap"><footer class="fl foot rise"><a class="logo" href="/" aria-label="SNDT home page">{MARK}</a>'
            f'<div><b style="font-size:13px">SNDT</b><br><small>{v + " · " if v else ""}free and open source · AGPL-3.0</small></div>'
            f'<div class="sp"></div><nav class="flinks" aria-label="More">{a}</nav></footer></div>')

def fill(html, cur, extra=''):
    """Writes the shared parts into a page's markers."""
    html = re.sub(r'<!--site:head-->.*?<!--/site:head-->', lambda m: f'<!--site:head-->\n{HEAD}\n<!--/site:head-->', html, flags=re.S)
    html = re.sub(r'<!--site:top-->.*?<!--/site:top-->', lambda m: f'<!--site:top-->{topbar(cur, extra)}<!--/site:top-->', html, flags=re.S)
    html = re.sub(r'<!--site:foot-->.*?<!--/site:foot-->', lambda m: f'<!--site:foot-->{footer()}<!--/site:foot-->', html, flags=re.S)
    return html

SEARCH = ('<label class="fl find in d2">' + ic('search') + '<input id="q" type="search" placeholder="Search the handbook" autocomplete="off" aria-label="Search the handbook"><kbd>/</kbd></label>')

PAGES = [('src/landing.html', 'home', ''), ('src/handbook.html', 'handbook', SEARCH), ('site/privacy/index.html', '', ''),
         ('site/terms/index.html', '', ''), ('site/trains/index.html', 'trains', '')]

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(__file__), '..'))
    for path, cur, extra in PAGES:
        s = open(path, encoding='utf-8').read()
        n = fill(s, cur, extra)
        if '<!--site:top-->' not in s: print('no markers in', path); continue
        if n != s: open(path, 'w', encoding='utf-8').write(n); print('updated', path)
