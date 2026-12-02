"""The Library: an index page and one page per article.

An article is a file with header lines (title, description, date, date_text, reader, minutes, cta), a blank line, then
its body. Approved articles live in tools/articles/ and are published. Drafts live in design/articles-drafts/ on the
owner's machine and appear only in the options preview.
"""
import html, os

GO = ('<svg class="go" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">'
      '<path d="M4 12h15M13 6l6 6-6 6"/></svg>')


def load(approved_dir, drafts_dir, with_drafts):
    out = []
    for folder, draft in ((approved_dir, False), (drafts_dir, True)):
        if (draft and not with_drafts) or not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if not name.endswith('.html'):
                continue
            meta_txt, body = open(os.path.join(folder, name), encoding='utf-8').read().split('\n\n', 1)
            meta = dict(line.split(': ', 1) for line in meta_txt.strip().split('\n'))
            out.append(dict(meta, slug=name[:-5], body=body.strip(), draft=draft))
    return sorted(out, key=lambda a: a['date'], reverse=True)


def write(arts, out_dir, wrap):
    """wrap(slug, title, description, main_html, noindex) returns a whole page."""
    e = html.escape
    os.makedirs(os.path.join(out_dir, 'library'), exist_ok=True)
    made = ['library/']
    items = ''
    for a in arts:
        flag = ' · DRAFT, not approved' if a['draft'] else ''
        items += ('\n      <li><a href="/library/' + a['slug'] + '"><span class="lib-for">' + e(a['reader']) + '</span><b>'
                  + e(a['title']) + '</b><span>' + e(a['description']) + '</span><span class="lib-meta">'
                  + e(a['minutes']) + ' minute read' + flag + '</span></a></li>')
    index = '''<section class="page-head deep" aria-labelledby="h-page">
  <div class="wrap">
    <p class="label">Library</p>
    <h1 id="h-page">Short guides for people whose numbers have to be right.</h1>
    <p class="lede">Practical notes on closing the books, checking figures, handling client data and buying software. Published by Alra Intelligence. No sign-up.</p>
  </div>
</section>

<section class="band first" aria-label="Articles">
  <div class="wrap">
    <ul class="lib-list">''' + items + '''
    </ul>
  </div>
</section>

<section class="band cta-band" aria-label="Next step">
  <div class="wrap">
    <h2>See one of these problems in your own work?</h2>
    <p class="lede">Tell Alra where the work stalls. The first call is 30 minutes and costs nothing.</p>
    <div class="actions"><a class="btn" href="/contact">Ask for the first call</a><a class="btn ghost" href="/how-it-works">How the Readiness Assessment works</a></div>
  </div>
</section>
'''
    open(os.path.join(out_dir, 'library', 'index.html'), 'w', encoding='utf-8').write(
        wrap('library/', 'Library | Alra Intelligence',
             'Short practical guides on closing the books, checking figures, handling client data and buying software.', index, False))
    for a in arts:
        main = ('''<section class="page-head deep" aria-labelledby="h-page">
  <div class="wrap">
    <p class="label"><a href="/library/">Library</a> · ''' + e(a['reader']) + '''</p>
    <h1 id="h-page">''' + e(a['title']) + '''</h1>
    <p class="lede">''' + e(a['description']) + '''</p>
    <p class="note">By Alra Intelligence · ''' + e(a['date_text']) + ' · ' + e(a['minutes']) + ''' minute read</p>
  </div>
</section>

<article class="doc article">
  <div class="wrap">
''' + a['body'] + '''
  </div>
</article>

<section class="band cta-band" aria-label="Next step">
  <div class="wrap">
    <h2>''' + e(a['cta']) + '''</h2>
    <p class="lede">Tell Alra where the work stalls. The first call is 30 minutes and costs nothing.</p>
    <div class="actions"><a class="btn" href="/contact">Ask for the first call</a><a class="more" href="/library/">More from the library''' + GO + '''</a></div>
  </div>
</section>
''')
        open(os.path.join(out_dir, 'library', a['slug'] + '.html'), 'w', encoding='utf-8').write(
            wrap('library/' + a['slug'], a['title'] + ' | Alra Intelligence', a['description'], main, a['draft']))
        if not a['draft']:
            made.append('library/' + a['slug'])
    return made
