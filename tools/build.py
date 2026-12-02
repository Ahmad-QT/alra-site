#!/usr/bin/env python3
"""Builds the site into public/ from tools/pages/*.html, tools/site.css and tools/static/.

Each file in tools/pages/ is one page: a few header lines (key: value), a blank line, then the page's <main> content.
The shared head, header, navigation and footer live here, so they are written once.
Run:  python3 tools/build.py              the site, into public/ (what GitHub Pages publishes)
      python3 tools/build.py --options    every color scheme and the comparison pages, into design/preview/ (never published)
"""
import json, os, re, html, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
PAGES = os.path.join(HERE, 'pages')
OPTIONS = '--options' in sys.argv            # build the saved options preview into design/preview instead of the site
OUT = os.path.join(ROOT, 'design', 'preview') if OPTIONS else os.path.join(ROOT, 'public')
V = '31'  # bump when site.css or site.js changes
ORIGIN = 'https://alraintelligence.com'

# The site's color scheme. To switch: change SCHEME to green, indigo or live, then run this file. See design/README.md.
SCHEME = 'blue'
# Sentences that wait for the owner's yes. Their words are kept out of this public repository, in design/pending-sentences.json.
# When he approves one: write its words into the <mark> in the page source and add its id here.
APPROVED = set()

sys.path.insert(0, HERE)
import themes        # every color scheme's values
import library       # the Library index and article pages
import screens       # the example screens on Who it is for
if OPTIONS:              # the comparison pages exist only on the owner's machine (see .gitignore)
    import draft_logos, draft_themes

# Draft only. What /colors recommends; edit here.
RECOMMENDATION = '''      <h2 id="h-rec">Midnight blue, with three things from the live site.</h2>
    </div>
    <div class="verdict">
      <p>Your buyers are finance teams, funds, fintech companies and accounting firms, and the thing they must decide is whether to trust a new company with their data. Blue is the only option with evidence for exactly that, and it is weak for none of the eight kinds of organization.</p>
      <p>Option 4 is the most memorable and it is already yours. Its weakness is the one the evidence names: a dark page with a bright green accent reads as a trading app or a startup, and most partners and finance chiefs will meet Alra on a light page. An independent design review of the live site against this draft reached the same view: keep the light page, and carry over the live site's signatures rather than its palette.</p>
      <p>Those signatures work in any of the four: the phrase in italic accent color in the headline, the typewriter-style labels, and the wordmark with a dot. Option 4 shows all three. Say the word and they go into whichever option you pick.</p>
      <p>Evergreen is the choice if keeping Alra visibly apart from any other company matters more than fitting fintech. Indigo is the choice if you want Alra to read as a technology company first.</p>
    </div>
    <p class="note">Whichever you pick, the business card, the browser-tab icon and the share image follow it.</p>'''

NAV = [('/services', 'Services'), ('/who-it-is-for', 'Who it is for'), ('/how-it-works', 'How it works'),
       ('/your-data', 'Your data'), ('/about', 'About')]

LD = ('{"@context":"https://schema.org","@graph":[{"@type":"Organization","@id":"https://alraintelligence.com/#org",'
      '"name":"Alra Intelligence","legalName":"Alra Intelligence LLC","url":"https://alraintelligence.com/",'
      '"email":"ahmad@alraintelligence.com","description":"Alra Intelligence assesses, builds, hosts and runs the systems a firm or company runs on, '
      'and is the company behind EchoFit.","address":{"@type":"PostalAddress","streetAddress":"30 N Gould St, Ste N",'
      '"addressLocality":"Sheridan","addressRegion":"WY","postalCode":"82801","addressCountry":"US"},"areaServed":"US",'
      '"knowsAbout":["Operations dashboards","Data validation and reconciliation","Client intake and onboarding",'
      '"Document automation","Systems integration","Custom software","Applied AI with human review"]},'
      '{"@type":"WebSite","@id":"https://alraintelligence.com/#site","url":"https://alraintelligence.com/",'
      '"name":"Alra Intelligence","publisher":{"@id":"https://alraintelligence.com/#org"}}]}')


ORG_REF = {"@type": "Organization", "@id": "https://alraintelligence.com/#org", "name": "Alra Intelligence", "url": "https://alraintelligence.com/"}
PAGE_TYPE = {'about': 'AboutPage', 'contact': 'ContactPage', 'how-it-works': 'FAQPage'}


def _text(fragment):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', fragment))).strip()


def page_data(slug, title, desc, body):
    """What a search engine reads about an inner page, taken from the page's own words so the two cannot disagree:
    where the page sits, each service on Services, and each question and answer on How it works."""
    url = ORIGIN + '/' + slug
    name = title.split(' | ')[0]
    page = {"@type": PAGE_TYPE.get(slug, 'WebPage'), "@id": url + '#page', "url": url, "name": name, "description": desc,
            "isPartOf": {"@id": "https://alraintelligence.com/#site"}, "publisher": ORG_REF}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Alra Intelligence", "item": ORIGIN + '/'},
        {"@type": "ListItem", "position": 2, "name": name, "item": url}]}
    graph = [page, crumbs]
    if slug == 'how-it-works':
        page["mainEntity"] = [
            {"@type": "Question", "name": _text(q), "acceptedAnswer": {"@type": "Answer", "text": _text(a)}}
            for q, a in re.findall(r'<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', body, flags=re.S)]
    if slug == 'services':
        for sid, h, rest in re.findall(r'<article class="svc" id="([a-z-]+)">\s*<h2>(.*?)</h2>(.*?)</article>', body, flags=re.S):
            first = re.search(r'<p>(.*?)</p>', rest, flags=re.S)
            graph.append({"@type": "Service", "@id": f'{url}#{sid}', "url": f'{url}#{sid}', "name": _text(h), "serviceType": _text(h),
                          "description": _text(first.group(1)) if first else desc, "provider": ORG_REF, "areaServed": "US"})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(',', ':'))
    return '<script type="application/ld+json">' + data.replace('</', '<\\/') + '</script>\n'


def head(slug, title, desc, form, script_file=None):
    url = ORIGIN + ('/' if slug == 'index' else '/' + slug)
    connect = " connect-src https://alra-api.vercel.app;" if form else ""
    script = " script-src 'self';" if (form or script_file) else ""
    e = html.escape
    out = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self';{script} font-src 'self'; img-src 'self';{connect} form-action 'none'; base-uri 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Alra Intelligence">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ORIGIN}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{themes.BY_KEY[SCHEME]['light']['deep']}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/source-serif-4-display-600.woff" as="font" type="font/woff" crossorigin>
<link rel="preload" href="/assets/fonts/inter-400.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={V}">
'''
    if slug == 'logos':
        out += f'<link rel="stylesheet" href="/assets/logos.css?v={V}">\n'
    if slug == '404':
        out = out.replace(f'<link rel="canonical" href="{url}">\n', '<meta name="robots" content="noindex">\n').replace(f'<meta property="og:url" content="{url}">\n', '')
    if slug == 'index':
        out += f'<script type="application/ld+json">{LD}</script>\n'
    return out + '</head>\n'


def header(slug):
    def item(href, label):
        cur = ' aria-current="page"' if href.strip('/') == slug.split('/')[0] else ''
        return f'<li><a href="{href}"{cur}>{label}</a></li>'
    links = '\n        '.join(item(h, l) for h, l in NAV)
    return f'''<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap">
    <a class="wordmark" href="/" aria-label="Alra Intelligence, home"><svg class="logo" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true" focusable="false"><path class="lg-a" d="M10.5 56 L32 8.5 L53.5 56"/><path class="lg-k" d="M25 39 L31 46 L51 18.5"/><path class="lg-c" d="M25 39 L31 46 L51 18.5"/></svg>Alra Intelligence</a>
    <nav class="site-nav" aria-label="Main">
      <ul>
        {links}
      </ul>
    </nav>
    <a class="head-cta" href="/contact">Contact</a>
    <details class="menu">
      <summary>Menu</summary>
      <nav aria-label="Main, phone">
        <ul>
        {links}
        <li><a href="/echofit">EchoFit</a></li>
        </ul>
      </nav>
    </details>
  </div>
</header>

<main id="main">
'''


FOOT = '''</main>

<footer class="site-foot deep">
  <div class="wrap">
    <div class="foot-cols">
      <p class="entity"><strong>Alra Intelligence LLC</strong>, a Wyoming limited liability company<br>Registered office: 30 N Gould St, Ste N, Sheridan, WY 82801, USA</p>
      <nav aria-label="Site">
        <ul>
          <li><a href="/services">Services</a></li>
          <li><a href="/who-it-is-for">Who it is for</a></li>
          <li><a href="/how-it-works">How it works</a></li>
          <li><a href="/your-data">Your data</a></li>
          <li><a href="/about">About</a></li>
          <li><a href="/echofit">EchoFit</a></li>
          <li><a href="/contact">Contact</a></li>
        </ul>
      </nav>
      <nav aria-label="Legal">
        <ul>
          <li><a href="/privacy">Privacy policy</a></li>
          <li><a href="/terms">Terms of use</a></li>
          <li><a href="mailto:ahmad@alraintelligence.com">ahmad@alraintelligence.com</a></li>
        </ul>
      </nav>
    </div>
    <p>&copy; 2026 Alra Intelligence LLC</p>
  </div>
</footer>
'''


def tokens(scheme):
    p = themes.BY_KEY[scheme]['light']
    return ' '.join(f'--{k}: {p[k]};' for k in themes.ORDER)


def stylesheet():
    css = open(os.path.join(HERE, 'site.css'), encoding='utf-8').read()
    a, b = css.index('/* TOKENS:BEGIN'), css.index('/* TOKENS:END */')
    css = css[:a] + '/* TOKENS:BEGIN  written by tools/build.py: ' + themes.BY_KEY[SCHEME]['name'] + ' */\n  ' + tokens(SCHEME) + '\n  ' + css[b:]
    if OPTIONS:
        opt = open(os.path.join(HERE, 'options.css'), encoding='utf-8').read()
        a, b = opt.index('/* THEMES:BEGIN */'), opt.index('/* THEMES:END */')
        css += opt[:a] + '/* THEMES:BEGIN */\n' + themes.css() + '\n' + opt[b:]
    return css


MARK = re.compile(r'<mark class="tbc" data-id="([a-z0-9-]+)" data-key="([a-z0-9-]+)"(?: data-else="([^"]*)")?>(.*?)</mark>', re.S)
_pending_file = os.path.join(ROOT, 'design', 'pending-sentences.json')   # not in the repository
PENDING = json.load(open(_pending_file, encoding='utf-8')) if os.path.exists(_pending_file) else {}


def settle(body):
    """Sentences waiting for the owner's yes. Approved: plain text. Options preview: highlighted. Otherwise: left out."""
    if not OPTIONS:
        body = re.sub(r'\n[ ]*<details data-tbc="([a-z0-9-]+)">.*?</details>', lambda m: m.group(0).replace(f' data-tbc="{m.group(1)}"', '') if m.group(1) in APPROVED else '', body, flags=re.S)
    def one(m):
        text = m.group(4) or PENDING.get(m.group(2), '')
        if m.group(1) in APPROVED and text: return text
        if OPTIONS and text: return f'<mark class="tbc">{text}</mark>'
        return m.group(3) or ''
    body = MARK.sub(one, body)
    if not OPTIONS:
        body = re.sub(r'[ ]{2,}', ' ', body)
        body = re.sub(r'[ ]+</(p|li)>', r'</\1>', body)
    return body


def example_screens(body):
    """Replace <!--screen:KEY--> with that kind of firm's example screen (tools/screens.py)."""
    body = re.sub(r'<!--sx:([a-z]+)-->', lambda m: screens.inner(m.group(1)), body)   # the home page's rotating examples
    return re.sub(r'<!--screen:([a-z]+)-->', lambda m: screens.figure(m.group(1)), body)


def copy_tree(src, dst):
    for base, _, files in os.walk(src):
        rel = os.path.relpath(base, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in files:
            shutil.copy2(os.path.join(base, f), os.path.join(dst, rel, f))


def static_files():
    assets = os.path.join(OUT, 'assets')
    os.makedirs(assets, exist_ok=True)
    copy_tree(os.path.join(HERE, 'static'), OUT)                       # fonts, images, scripts, robots.txt, .nojekyll
    open(os.path.join(assets, 'site.css'), 'w', encoding='utf-8').write(stylesheet())
    brand = os.path.join(ROOT, 'design', 'brand', SCHEME)              # made by tools/make_brand.js
    shutil.copy2(os.path.join(brand, 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
    shutil.copy2(os.path.join(brand, 'apple-touch-icon.png'), os.path.join(OUT, 'apple-touch-icon.png'))
    shutil.copy2(os.path.join(brand, 'icon-192.png'), os.path.join(assets, 'icon-192.png'))
    shutil.copy2(os.path.join(brand, 'og-image.png'), os.path.join(assets, 'og-image.png'))
    if OPTIONS:
        copy_tree(os.path.join(ROOT, 'design', 'brand'), os.path.join(assets, 'brand'))
        shutil.copy2(os.path.join(HERE, 'logos.css'), os.path.join(assets, 'logos.css'))


def build():
    global FOOT
    made = []
    static_files()
    arts = library.load(os.path.join(HERE, 'articles'), os.path.join(ROOT, 'design', 'articles-drafts'), OPTIONS)
    if arts and ('/library/', 'Library') not in NAV:      # the Library is linked only once it has something to show
        NAV.insert(4, ('/library/', 'Library'))
        FOOT = FOOT.replace('<li><a href="/about">About</a></li>', '<li><a href="/library/">Library</a></li>\n          <li><a href="/about">About</a></li>', 1)
    if OPTIONS:
        open(os.path.join(PAGES, 'colors.html'), 'w', encoding='utf-8').write(draft_themes.colors_page(RECOMMENDATION))
        open(os.path.join(PAGES, 'logos.html'), 'w', encoding='utf-8').write(draft_logos.page(draft_logos.RECOMMENDATION))
    for name in sorted(os.listdir(PAGES)):
        if not name.endswith('.html'):
            continue
        slug = name[:-5]
        raw = open(os.path.join(PAGES, name), encoding='utf-8').read()
        meta_txt, body = raw.split('\n\n', 1)
        meta = dict(l.split(': ', 1) for l in meta_txt.strip().split('\n'))
        draft = meta.get('draft') == 'yes'
        if draft and not OPTIONS:
            continue                                                   # comparison pages are never published
        form = meta.get('form') == 'yes'
        extra = meta.get('script')
        settled = settle(example_screens(body)).rstrip()
        top = head(slug, meta['title'], meta['description'], form, extra)
        if not draft and slug not in ('index', '404'):
            top = top.replace('</head>\n', page_data(slug, meta['title'], meta['description'], settled) + '</head>\n', 1)
        page = top + header(slug) + settled + '\n' + FOOT
        if form:
            page += f'\n<script src="/assets/site.js?v={V}" defer></script>\n'
        if extra:
            page += f'\n<script src="/assets/{extra}?v={V}" defer></script>\n'
        page += '</body>\n</html>\n'
        if draft:
            page = page.replace('<meta name="referrer"', '<meta name="robots" content="noindex">\n<meta name="referrer"', 1)
            if meta.get('theme'):
                page = page.replace('<html lang="en">', f'<html lang="en" class="t-{meta["theme"]}">', 1)
                page = re.sub(r'href="/(?!assets/|favicon|apple-touch|colors|logos)([a-z0-9-]*)((?:#[a-z0-9-]+)?)"',
                              lambda m: f'href="/{meta["theme"]}/{m.group(1)}{m.group(2)}"', page)
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(page)
        if not draft:
            made.append(name)
        if OPTIONS and not draft:
            # The whole site in each color scheme. /<key>/ follows the device, /<key>-light/ and /<key>-dark/ force one.
            for t in themes.THEMES:
                key = t['key']
                for variant in ('', 'light', 'dark'):
                    folder = key + ('-' + variant if variant else '')
                    cls = f't-{key}' + (f' is-{variant}' if variant else '')
                    d = page.replace('<html lang="en">', f'<html lang="en" class="{cls}">', 1)
                    d = d.replace('<meta name="referrer"', '<meta name="robots" content="noindex">\n<meta name="referrer"', 1)
                    d = d.replace('href="/favicon.ico"', f'href="/assets/brand/{key}/favicon.ico"').replace('href="/assets/icon-192.png"', f'href="/assets/brand/{key}/icon-192.png"').replace('href="/apple-touch-icon.png"', f'href="/assets/brand/{key}/apple-touch-icon.png"')
                    d = re.sub(r'href="/(?!assets/|favicon|apple-touch|colors)([a-z0-9-]*)((?:#[a-z0-9-]+)?)"',
                               lambda m: f'href="/{folder}/{m.group(1)}{m.group(2)}"', d)
                    here = '' if slug == 'index' else slug
                    showing = {'': 'following your device', 'light': 'forced light', 'dark': 'forced dark'}[variant]
                    strip = (f'<p class="draft-strip">Option {t["n"]}: {html.escape(t["name"])} ({showing}). '
                             f'<a href="/{key}-light/{here}">Light</a> <a href="/{key}-dark/{here}">Dark</a> '
                             f'<a href="/{key}/{here}">Device</a> <a href="/colors#{key}">All four options</a></p>\n')
                    d = d.replace('<a class="skip"', strip + '<a class="skip"', 1)
                    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
                    open(os.path.join(OUT, folder, name), 'w', encoding='utf-8').write(d)
    def wrap(slug, title, desc, main, noindex):
        page = head(slug, title, desc, False) + header(slug) + main.rstrip() + '\n' + FOOT + '</body>\n</html>\n'
        return page.replace('<meta name="referrer"', '<meta name="robots" content="noindex">\n<meta name="referrer"', 1) if noindex else page
    lib = library.write(arts, OUT, wrap) if arts else []
    urls = ''.join(f'  <url><loc>{ORIGIN}/{"" if n == "index.html" else n[:-5]}</loc></url>\n' for n in made if n != '404.html') + ''.join(f'  <url><loc>{ORIGIN}/{u}</loc></url>\n' for u in lib)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
    waiting = sorted({m.group(1) for n in os.listdir(PAGES) if n.endswith('.html') for m in MARK.finditer(open(os.path.join(PAGES, n), encoding='utf-8').read())} - APPROVED)
    if waiting and not OPTIONS:
        print(f'Left out of the published site until approved ({len(waiting)}): ' + ', '.join(waiting))
    return made


if __name__ == '__main__':
    print('built:', ', '.join(build()))
