"""Search-engine pages for Places, Please!

Called by build.py. From the listings block it makes:
  * event data (schema.org JSON-LD) for the main page, so search engines can show each performance,
  * a page for each town and each venue, under towns/ and venues/, readable without JavaScript,
  * sitemap.xml, whose dates change only when a page's own listings change,
  * src/page-state.json, a fingerprint of each page's listings and the date they last changed.
    The workflow reads it to decide which pages to tell search engines about. Never edit it by hand.

Only listings whose date and venue are confirmed get event data: a listing with a "check before
you go" note that questions its source, date, venue or title, or with no named venue, is shown on
the pages as usual but is left out of the event data.
"""
import datetime, hashlib, html, json, pathlib, re
from zoneinfo import ZoneInfo

CT = ZoneInfo('America/Chicago')
CATS = dict(th='Theatre', op='Opera', da='Ballet & Dance', cl='Symphony & Classical', co='Concerts')
CATS_SHORT = dict(th='Theatre', op='Opera', da='Dance', cl='Classical', co='Concert')
CAT_WORDS = dict(th='theatre', op='opera', da='ballet and dance', cl='symphony and classical music', co='concerts')
TAGS = dict(free='Free', youth='Youth cast', comm='School, church or studio', tour='National tour', univ='University')
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
MONL = 'January February March April May June July August September October November December'.split()
WD = 'Mon Tue Wed Thu Fri Sat Sun'.split()            # Python weekday() order
WDL = 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()
ORDER = ['Shreveport', 'Bossier City', 'Minden', 'Ruston', 'Monroe', 'West Monroe', 'Natchitoches', 'El Dorado']
NO_VENUE = re.compile(r'to be announced|\bTBA\b', re.I)
# Notes that question where the listing came from, or its date, venue or title. Such listings stay
# off the event data. Notes about price or exact start time alone do not exclude a listing.
UNSURE = re.compile(r'confirm|check before you go|check with|not on the .*own site|'
                    r'does not print the year|prints 20\d\d|not been announced|has not posted', re.I)
# Companies that perform their own shows, so they can be named as the performer. Venues and
# presenters (the Strand, the Dixie, the Municipal Auditorium, Murphy Arts District, schools that
# host outside groups) are left out: their acts change show by show and are not always named.
PERFORMS = {'slt', 'rct', 'sc', 'stc', 'ltu', 'mso', 'saso', 'sso', 'nnso', 'so', 'smb', 'ldb'}
# Event pictures are the site's own category artwork (img/events), never venue or performer photos.
LISTINGS_RX = r'<script type="application/json" id="listings">(.*?)</script>'

def e(s): return html.escape(str(s), quote=True)
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower().replace('&', ' and ')).strip('-')
def pd(s): return datetime.date.fromisoformat(s)
def md(d): return f'{MON[d.month-1]} {d.day}'
def state(town): return 'AR' if town == 'El Dorado' else 'LA'
def state_name(town): return 'Arkansas' if town == 'El Dorado' else 'Louisiana'
def today_ct(): return datetime.datetime.now(CT).date()

def load(page_html):
    m = re.search(LISTINGS_RX, page_html, re.S); assert m, 'no listings block found'
    return json.loads(m.group(1))

def shows_from(D, today):
    """The same list, order and ids the page's own script makes."""
    towns = sorted({o['town'] for o in D['orgs'].values()}, key=len, reverse=True)
    out = []
    for x in D['shows']:
        if not x or not x.get('s') or x.get('o') not in D['orgs']: continue
        o = D['orgs'][x['o']]; S = pd(x['s']); E = pd(x.get('e') or x['s'])
        if E < today: continue
        venue = x['v'] if 'v' in x else o['v']
        addr = x['a'] if 'a' in x else ('' if 'v' in x else o.get('a', ''))
        note = x.get('n', '')
        if note.startswith('@'): note = D['notes'][note[1:]]
        # A venue written as "Name, Town" sits in that town even when its company is listed elsewhere.
        vtown = next((t for t in towns if venue.endswith(', ' + t)), o['town'])
        ll = x.get('ll') if 'v' in x else (x.get('ll') or o.get('ll'))
        out.append(dict(raw=x, t=x['t'], c=x['c'], sub=x.get('sub', ''), org=o, okey=x['o'], S=S, E=E,
                        venue=venue, addr=addr, town=o['town'], vtown=vtown, w=x.get('w', ''), p=x.get('p', ''),
                        x=x.get('x', ''), src=x.get('u') or o['u'], d=x.get('d', ''), note=note,
                        tags=x.get('g', []), ck=pd(x['ck']) if x.get('ck') else None,
                        lo=x['lo'] if isinstance(x.get('lo'), (int, float)) else None, ll=ll))
    # JavaScript sorts by max(S, today), then E, then title; ties keep list order (stable sort).
    out.sort(key=lambda s: (max(s['S'], today), s['E'], s['t'].lower()))
    seen = set()
    for s in out:
        b = 'show-' + ((re.sub(r'[^a-z0-9]+', '-', s['t'].lower()).strip('-')[:48]) or 'x') + '-' + s['S'].strftime('%Y%m%d')
        i, k = b, 2
        while i in seen: i, k = f'{b}-{k}', k + 1
        seen.add(i); s['id'] = i
    return out

# ---------- what counts as a change ----------
# A page is "changed", for its sitemap date and for telling search engines, only when the listings it
# shows change: a show is added, edited, cancelled or over. It is not changed when a "Checked" date
# moves, when a running show's label goes from "Opens" to "Closes", or when another town's count of
# listings goes up or down. Bing's guidance: lastmod is the date the page's content really changed,
# and IndexNow is for pages that were added, meaningfully updated or removed.
STATE = 'src/page-state.json'

def essence(s):
    """What makes a listing the listing it is. Leaves out the date it was last checked."""
    return [s['t'], s['c'], s['sub'], s['org']['n'], s['S'].isoformat(), s['E'].isoformat(), s['venue'], s['addr'],
            s['town'], s['vtown'], s['w'], s['p'], s['x'], s['src'], s['d'], s['note'], sorted(s['tags']), s['lo'], s['ll']]

def listing_set(shows):
    """A group of listings in an order that does not depend on today's date."""
    return sorted(json.dumps(essence(s), ensure_ascii=False) for s in shows)

def fingerprint(*parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()[:16]

# ---------- event data ----------
def start_time(s):
    """A clock time only for a one-day show whose times begin with one plain start time."""
    if s['E'] != s['S']: return None
    m = re.match(r'(\d{1,2}):(\d\d)\s*(AM|PM)\b', s['w'])
    if not m: return None
    h = int(m.group(1)) % 12 + (12 if m.group(3) == 'PM' else 0)
    return datetime.datetime(s['S'].year, s['S'].month, s['S'].day, h, int(m.group(2)), tzinfo=CT)

def certain(s):
    if NO_VENUE.search(s['venue'] or ''): return False, 'no venue named yet'
    if s['note'] and UNSURE.search(s['note']): return False, 'its note asks people to confirm'
    if s['w'][:9].lower() in ('cancelled', 'postponed'): return False, 'cancelled or postponed'
    return True, ''

def event(s, site):
    t = start_time(s)
    ev = {'@type': 'Event', 'name': s['t'],
          'startDate': t.isoformat() if t else s['S'].isoformat(),
          'eventStatus': 'https://schema.org/EventScheduled',
          'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode'}
    # A one-day show ends the same day; the date alone says so without inventing an end time.
    ev['endDate'] = s['E'].isoformat()
    addr = {'@type': 'PostalAddress', 'addressLocality': s['vtown'], 'addressRegion': state(s['vtown']), 'addressCountry': 'US'}
    if s['addr']: addr['streetAddress'] = s['addr']
    place = {'@type': 'Place', 'name': s['venue'], 'address': addr}
    if s['ll'] and len(s['ll']) == 2:
        place['geo'] = {'@type': 'GeoCoordinates', 'latitude': s['ll'][0], 'longitude': s['ll'][1]}
    ev['location'] = place
    desc = (s['d'] or s['sub'] or CATS[s['c']]).rstrip('.') + '.'
    ev['description'] = f"{desc} Presented by {s['org']['n']}." + (f" Times: {s['w']}." if s['w'] else '')
    ev['organizer'] = {'@type': 'Organization', 'name': s['org']['n'], 'url': s['org']['u']}
    if s['okey'] in PERFORMS:
        ev['performer'] = {'@type': 'PerformingGroup', 'name': s['org']['n'], 'url': s['org']['u']}
    ev['image'] = [f"{site}/img/events/{s['c']}-{r}.jpg" for r in ('1x1', '4x3', '16x9')]
    if s['lo'] is not None:
        ev['offers'] = {'@type': 'Offer', 'price': s['lo'], 'priceCurrency': 'USD', 'url': s['x'] or s['src']}
        if s['lo'] == 0: ev['isAccessibleForFree'] = True
    ev['url'] = f"{site}/#{s['id']}"
    return ev

def jsonld(objs):
    j = json.dumps({'@context': 'https://schema.org', '@graph': objs} if isinstance(objs, list) else objs,
                   ensure_ascii=False, separators=(',', ':'))
    return '<script type="application/ld+json">' + j.replace('</', '<\\/') + '</script>'

def events_block(shows, site):
    return jsonld([event(s, site) for s in shows if certain(s)[0]])

# ---------- static pages ----------
def date_block(s, today):
    S, E = s['S'], s['E']; days = (E - S).days
    if not days:
        return f'<div class="pg-date"><span class="d">{md(S)}</span><span class="w">{WDL[S.weekday()]}</span></div>'
    same = S.month == E.month and S.year == E.year
    rng = f'{md(S)}–{E.day}' if same else f'{md(S)} – {md(E)}'
    w = f'{WD[S.weekday()]} to {WD[E.weekday()]}' if days <= 6 else (f'Opens {WDL[S.weekday()]}' if S > today else f'Closes {WDL[E.weekday()]}')
    return f'<div class="pg-date"><span class="d{"" if same else " sm"}">{rng}</span><span class="w">{w}</span></div>'

def card(s, today, checked, show_venue_link=True):
    where = []
    if s['venue'] and s['venue'] != s['org']['n']: where.append(s['venue'])
    if s['addr']: where.append(s['addr'])
    where.append(s['town'])
    chips = ([f'<span class="chip">{e(s["sub"])}</span>'] if s['sub'] else []) + [f'<span class="chip">{e(TAGS[t])}</span>' for t in s['tags'] if t in TAGS]
    out = [f'<article class="pg deco" id="{s["id"]}">',
           f'<div class="pg-top">{date_block(s, today)}<span class="cat"><svg class="em" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><use href="#i-{s["c"]}"/></svg><span>{CATS_SHORT[s["c"]]}</span></span></div>',
           '<div class="pg-body">', f'<h3>{e(s["t"])}</h3>', f'<p class="org">{e(s["org"]["n"])}</p>']
    wtxt = e(', '.join(where))
    if show_venue_link and s.get('vurl'): wtxt = f'<a href="{s["vurl"]}">{wtxt}</a>'
    out.append(f'<p class="where">{wtxt}</p>')
    for k, cls in (('w', 'when'), ('d', 'desc'), ('p', 'price')):
        if s[k]: out.append(f'<p class="{cls}">{e(s[k])}</p>')
    if chips: out.append('<div class="chips">' + ''.join(chips) + '</div>')
    if s['note']: out.append(f'<p class="flag"><strong>Check before you go: </strong>{e(s["note"])}</p>')
    out.append('</div><div class="pg-foot">')
    if s['x']: out.append(f'<a class="btn" href="{e(s["x"])}" target="_blank" rel="noopener">Tickets</a>')
    out.append(f'<a href="{e(s["src"])}" target="_blank" rel="noopener">Source</a>')
    out.append(f'<a href="/#{s["id"]}">On the full guide</a>')
    out.append(f'<span class="chk">Checked {md(s["ck"] or checked)}</span></div></article>')
    return '\n'.join(out)

def month_list(shows, today, checked, **kw):
    out, cur = [], None
    for s in shows:
        m = max(s['S'], today); key = (m.year, m.month)
        if key != cur:
            if cur: out.append('</div>')
            out.append(f'<h3 class="month">{MONL[m.month-1]} {m.year}</h3><div class="list">'); cur = key
        out.append(card(s, today, checked, **kw))
    if cur: out.append('</div>')
    return '\n'.join(out)

def kinds(shows):
    cs = [c for c in CATS if any(s['c'] == c for s in shows)]
    w = [CAT_WORDS[c] for c in cs]
    return w[0] if len(w) == 1 else ', '.join(w[:-1]) + ' and ' + w[-1]

def page(*, site, path, title, desc, h1, lede, body, ld, sprite, crumbs, noindex=False):
    url = site + path
    crumb_html = ' <span aria-hidden="true">›</span> '.join(
        f'<a href="{u}">{e(n)}</a>' if u else f'<span aria-current="page">{e(n)}</span>' for n, u in crumbs)
    crumb_ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, **({'item': site + u} if u else {})} for i, (n, u) in enumerate(crumbs)]}
    robots = '<meta name="robots" content="noindex">\n' if noindex else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Places, Please!">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0f1c">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/oswald-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/pages.css">
<script data-goatcounter="https://placesplease.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
{jsonld(crumb_ld)}
{ld}
</head>
<body>
{sprite}
<header class="ptop"><div class="wrap"><a class="brand" href="/">Places, Please!</a><span class="tag">What's on stage in north Louisiana and El Dorado</span></div></header>
<main class="wrap">
<nav class="crumbs" aria-label="Breadcrumb">{crumb_html}</nav>
<h1 class="rule-head">{e(h1)}</h1>
<p class="lede">{lede}</p>
{body}
</main>
<footer><div class="wrap">Places, Please! is a free community guide. It sells nothing: ticket links go to the venue or its box office. Dates and times change, so confirm with the source before you travel. <a href="/#add">Add your show</a></div></footer>
</body>
</html>
'''

def links_list(items):
    """items: (name, url, line)."""
    return '<ul class="mini">' + ''.join(
        f'<li><a class="n" href="{u}">{e(n)}</a><span class="s">{e(l)}</span></li>' for n, u, l in items) + '</ul>'

def plural(n, w): return f'{n} {w}{"" if n == 1 else "s"}'

def generate(page_html, site, root, today=None):
    """Write towns/, venues/ and src/page-state.json under root. Return the shows, the towns, their order
    and the sitemap entries (address, date its listings last changed), the main page first."""
    root = pathlib.Path(root); site = site.rstrip('/'); today = today or today_ct()
    D = load(page_html); checked = pd(D['checked'])
    shows = shows_from(D, today)
    sprite = re.search(r'<svg class="sprite".*?</svg>\n', page_html, re.S).group(0)

    towns = {}
    for s in shows: towns.setdefault(s['town'], []).append(s)
    town_order = sorted(towns, key=lambda t: (ORDER.index(t) if t in ORDER else 99, t))
    venues = {}
    for s in shows:
        # A venue page needs a named building: not a blank, a campus or district pin, or a name "as listed".
        if not s['venue'] or NO_VENUE.search(s['venue']) or s['venue'] == s['vtown'] or 'as listed' in s['venue'] \
                or (s['ll'] and len(s['ll']) == 3): continue
        k = slug(s['venue'] if s['venue'].endswith(', ' + s['vtown']) else f"{s['venue']} {s['vtown']}")
        v = venues.setdefault(k, dict(name=s['venue'], town=s['vtown'], addr=s['addr'], ll=s['ll'], shows=[]))
        v['shows'].append(s); s['vurl'] = f'/venues/{k}/'
        if not v['addr'] and s['addr']: v['addr'] = s['addr']

    pages = {}   # path -> html
    def town_url(t): return f'/towns/{slug(t)}/'
    for t in town_order:
        ss = towns[t]; vs = sorted({k for k, v in venues.items() if any(s in v['shows'] for s in ss)}, key=lambda k: venues[k]['name'])
        others = [x for x in town_order if x != t]
        body = (month_list(ss, today, checked)
                + '\n<section><h2 class="rule-head">Venues</h2>' + links_list(
                    [(venues[k]['name'], f'/venues/{k}/', plural(len(venues[k]['shows']), 'upcoming listing')) for k in vs]) + '</section>'
                + '\n<section><h2 class="rule-head">Other towns</h2>' + links_list(
                    [(x, town_url(x), plural(len(towns[x]), 'upcoming listing')) for x in others]) + '</section>'
                + '\n<p class="cta"><a class="btn" href="/">See every show on the full guide</a></p>')
        n = len(ss); place = f'{t}, {state_name(t)}'
        pages[town_url(t)] = page(
            site=site, path=town_url(t), title=f'Live Shows in {t}, {state(t)}: Theatre, Music & Dance | Places, Please!',
            desc=f'Upcoming {kinds(ss)} in {place}: {plural(n, "listing")} with dates, times, venues and ticket links, checked every week.',
            h1=f'Live shows in {t}', lede=f'{plural(n, "upcoming listing")} in {e(place)}, from {e(kinds(ss))}. Each one links to where we found it and says when we last checked. Updated every week.',
            body=body, ld=events_block(ss, site), sprite=sprite,
            crumbs=[('Places, Please!', '/'), (t, None)])
    for k, v in venues.items():
        ss = v['shows']; t = v['town']; addr = ', '.join(p for p in (v['addr'], f'{t}, {state(t)}') if p)
        name_has_town = v['name'].endswith(', ' + t)
        heading = v['name'] if name_has_town else f"{v['name']}, {t}"
        maplink = f' <a href="https://www.openstreetmap.org/?mlat={v["ll"][0]}&amp;mlon={v["ll"][1]}#map=17/{v["ll"][0]}/{v["ll"][1]}" target="_blank" rel="noopener">Map</a>' if v['ll'] and len(v['ll']) == 2 else ''
        body = (month_list(ss, today, checked, show_venue_link=False)
                + f'\n<p class="cta"><a class="btn ghost" href="{town_url(t) if t in towns else "/"}">More shows in {e(t)}</a> <a class="btn" href="/">The full guide</a></p>')
        pages[f'/venues/{k}/'] = page(
            site=site, path=f'/venues/{k}/', title=f'{heading}: Upcoming Shows | Places, Please!',
            desc=f'What\'s on at {heading}, {state_name(t)}: {plural(len(ss), "upcoming listing")} with dates, times and ticket links, checked every week.',
            h1=heading, lede=f'{e(addr)}.{maplink} {plural(len(ss), "upcoming listing")} here, checked every week.',
            body=body, ld=events_block(ss, site), sprite=sprite,
            crumbs=[('Places, Please!', '/'), (t, town_url(t) if t in towns else None), (v['name'], None)])

    # Pages made before whose town or venue has nothing coming up: keep the address, but ask search
    # engines to drop it until shows return, and leave it out of the sitemap.
    live = set(pages)
    for d in ('towns', 'venues'):
        for f in sorted((root / d).glob('*/index.html')) if (root / d).exists() else []:
            p = f'/{d}/{f.parent.name}/'
            if p in live: continue
            pages[p] = page(site=site, path=p, title='Nothing listed right now | Places, Please!',
                            desc='No upcoming performances are listed here right now.', h1='Nothing listed right now',
                            lede='There are no upcoming performances listed here at the moment. The guide is checked every week.',
                            body='<p class="cta"><a class="btn" href="/">See what\'s on across the region</a></p>',
                            ld='', sprite=sprite, crumbs=[('Places, Please!', '/'), ('Nothing listed', None)], noindex=True)

    # The files are always written as they should read today.
    for p, h in sorted(pages.items()):
        h = h.replace('href="/', 'href="../../')   # relative links work on any copy of the site
        f = root / p.strip('/') / 'index.html'
        if not f.exists() or f.read_text() != h: f.parent.mkdir(parents=True, exist_ok=True); f.write_text(h)

    # A fingerprint of what each page lists (see "what counts as a change" above).
    prints = {'/': fingerprint('home', listing_set(shows), D.get('soon', []), D.get('watch', []),
                               sorted([o['n'], o['town'], o['u']] for o in D['orgs'].values()))}
    for t in town_order: prints[town_url(t)] = fingerprint('town', t, listing_set(towns[t]))
    for k, v in venues.items(): prints[f'/venues/{k}/'] = fingerprint('venue', k, listing_set(v['shows']))
    for p in pages:
        if p not in live: prints[p] = 'nothing-listed'

    # Keep a page's date unless its fingerprint changes now. A page with no earlier record keeps the
    # date the sitemap already gives it, so adding this record re-dates nothing.
    old = {}
    sm = root / 'sitemap.xml'
    if sm.exists():
        for loc, lm in re.findall(r'<loc>([^<]+)</loc>(?:<lastmod>([^<]+)</lastmod>)?', sm.read_text()):
            old[loc] = lm
    sf = root / STATE
    before = json.loads(sf.read_text()) if sf.exists() else {}
    stamp = today.isoformat(); record = {}
    for p, fp in prints.items():
        was = before.get(p)
        if was and was.get('sig') == fp: record[p] = was
        else: record[p] = {'sig': fp, 'lastmod': stamp if was or not old.get(site + p) else old[site + p]}
    text = '{\n' + ',\n'.join(f'{json.dumps(p)}: {json.dumps(record[p], sort_keys=True)}' for p in sorted(record)) + '\n}\n'
    if not sf.exists() or sf.read_text() != text: sf.write_text(text)
    entries = [(site + '/', record['/']['lastmod'])] + [(site + p, record[p]['lastmod']) for p in sorted(live)]
    return shows, towns, town_order, entries

def town_links(towns, town_order):
    return links_list([(t, f'towns/{slug(t)}/', plural(len(towns[t]), 'upcoming listing')) for t in town_order])

def write_sitemap(root, entries):
    """entries: (address, date its listings last changed), the main page first."""
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + ''.join(f'  <url><loc>{e(u)}</loc><lastmod>{d}</lastmod></url>\n' for u, d in entries) + '</urlset>\n')
    f = pathlib.Path(root) / 'sitemap.xml'
    if not f.exists() or f.read_text() != xml: f.write_text(xml)

KEEP = (':root{', '*{', '[hidden]', 'html{', 'body{', 'a{', 'a:focus-visible', 'h1,h2,h3', '.wrap{', '.sprite', '.deco',
        '.rule-head', '.lede', 'section{', '.btn', '.month', '.list{', '.pg', '.cat', '.chips', '.chip', '.mini', 'footer{')
EXTRA = """
.ptop{border-bottom:3px double var(--gold);background:linear-gradient(180deg,#121a33,#0c1120)}
.ptop .wrap{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 18px;padding-top:14px;padding-bottom:12px}
.brand{font-family:var(--display);font-weight:var(--dw);text-transform:uppercase;letter-spacing:.03em;font-size:1.9rem;line-height:1.1;color:var(--gold-hi);text-decoration:none}
.ptop .tag{color:var(--gold);font-family:var(--display);text-transform:uppercase;letter-spacing:.06em;font-size:.9rem}
.crumbs{margin:18px 0 22px;color:var(--muted);font-size:.92rem;overflow-wrap:anywhere}
main>h1.rule-head{font-size:clamp(1.7rem,5vw,2.6rem)}
.pg .where a{color:var(--ivory)}
.mini a.n{color:var(--gold-hi)}
.cta{display:flex;flex-wrap:wrap;justify-content:center;gap:12px;margin:30px 0 10px}
footer a{color:var(--gold-hi)}
@media (max-width:640px){body{font-size:16px}.pg{padding:18px 18px 14px}.rule-head{gap:8px}.brand{font-size:1.6rem}}
"""
def make_css(template_text, font_css):
    """The page styles the town and venue pages share with the main page, taken from its template."""
    style = template_text.split('<style>', 1)[1].split('</style>', 1)[0]
    out, take, skip = [], False, False
    for line in style.split('\n'):
        if skip:                                  # inside an @media or @supports block of the main page
            skip = not line.startswith('}'); continue
        if take:
            out.append(line); take = not line.startswith('}'); continue
        if line.startswith('@'):
            skip = line.rstrip().endswith('{') and not line.startswith('@keyframes'); continue
        if line.startswith(KEEP):
            out.append(line); take = line.rstrip().endswith('{')
    return font_css + '\n' + '\n'.join(out) + EXTRA
