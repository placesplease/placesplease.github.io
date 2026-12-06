#!/usr/bin/env python3
"""Build the Places, Please! page.

The page is one HTML file. This script puts three things together: the template (layout, styles and
script), the Art Deco artwork drawn below as small SVGs, and the listings block, which it copies
unchanged from an existing copy of the page. Run:  python3 src/build.py
"""
import argparse, re, math, urllib.parse, pathlib
HERE=pathlib.Path(__file__).resolve().parent
TEMPLATE='template.html'
def uri(svg):
    svg=re.sub(r'\s*\n\s*','',svg.strip()); assert '"' not in svg
    return 'data:image/svg+xml,'+urllib.parse.quote(svg,safe=" ='/:;,.()-_!*")
X="xmlns='http://www.w3.org/2000/svg'"
G="<linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#f3e2ae'/><stop offset='.5' stop-color='#c9a45c'/><stop offset='1' stop-color='#94722f'/></linearGradient>"
def corner(t):
    return f"""<svg {X} width='20' height='20' viewBox='0 0 20 20'><g transform='{t}'>
<path d='M0 9H9V0' fill='none' stroke='#c8a55e' stroke-width='1.2'/>
<path d='M0 14H14V0' fill='none' stroke='#c8a55e' stroke-opacity='.55'/>
<rect width='4' height='4' fill='#c8a55e'/></g></svg>"""
CTL=corner(''); CTR=corner('translate(20 0) scale(-1 1)'); CBL=corner('translate(0 20) scale(1 -1)'); CBR=corner('translate(20 20) scale(-1 -1)')
def fan(t):
    rays=''
    for i,a in enumerate(range(-80,81,10)):
        r2=104 if i%2==0 else 72; an=math.radians(180+a)
        rays+=f"<path d='M{120+25*math.cos(an):.1f} {60+25*math.sin(an):.1f}L{120+r2*math.cos(an):.1f} {60+r2*math.sin(an):.1f}'/>"
    return f"""<svg {X} width='120' height='120' viewBox='0 0 120 120'><g transform='{t}'>
<g fill='none' stroke='#c8a55e' stroke-width='1.5' stroke-linecap='round'>{rays}<path d='M120 39A21 21 0 0 0 120 81'/></g>
<path d='M120 45A15 15 0 0 0 120 75Z' fill='#dcc07c'/></g></svg>"""
FANL=fan(''); FANR=fan('translate(120 0) scale(-1 1)')
DIA=f"""<svg {X} width='22' height='14' viewBox='0 0 22 14'>
<path d='M11 1L17 7L11 13L5 7Z' fill='none' stroke='#c8a55e' stroke-width='1.2'/>
<path d='M11 4L14 7L11 10L8 7Z' fill='#f1dfae'/>
<path d='M1 7L3.500 4.500L6 7L3.500 9.500ZM16 7L18.500 4.500L21 7L18.500 9.500Z' fill='#c8a55e'/></svg>"""
STEP=f"""<svg {X} width='160' height='24' viewBox='0 0 160 24'><g fill='none' stroke='#c8a55e' stroke-width='1.3'>
<path d='M0 23.300H52L64 11.300H96L108 23.300H160'/><path d='M62 23.300L80 5.300L98 23.300'/><path d='M70 23.300L80 13.300L90 23.300'/></g></svg>"""
def tie(t):
    return f"""<svg {X} viewBox='0 0 200 400' preserveAspectRatio='none'><defs>
<linearGradient id='c' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#0a0f1e'/><stop offset='.22' stop-color='#27375f'/><stop offset='.45' stop-color='#111932'/><stop offset='.7' stop-color='#2b3c6a'/><stop offset='1' stop-color='#0e162c'/></linearGradient>{G}</defs>
<g transform='{t}'>
<path d='M0 0H200C192 110 150 195 62 236C84 290 104 345 122 400H0Z' fill='url(#c)'/>
<g fill='none' stroke-linecap='round'>
<path d='M150 0C146 100 118 180 62 236' stroke='#060912' stroke-opacity='.55' stroke-width='3'/>
<path d='M102 0C100 100 86 180 60 234' stroke='#4459950' stroke-opacity='.4' stroke-width='2'/>
<path d='M52 0C52 110 54 190 58 234' stroke='#060912' stroke-opacity='.5' stroke-width='3'/>
<path d='M60 242C68 300 80 350 92 400' stroke='#060912' stroke-opacity='.5' stroke-width='3'/>
<path d='M52 244C50 300 50 350 52 400' stroke='#445995' stroke-opacity='.35' stroke-width='2'/>
<path d='M200 0C192 110 150 195 62 236C84 290 104 345 122 400' stroke='url(#g)' stroke-width='7'/>
<path d='M34 219Q50 236 67 238' stroke='#e3c786' stroke-width='8'/>
</g></g></svg>"""
TIEL=tie('').replace("#4459950","#445995"); TIER=tie('translate(200 0) scale(-1 1)').replace("#4459950","#445995")
SWAG=f"""<svg {X} width='240' height='80' viewBox='0 0 240 80'><defs>
<linearGradient id='n' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#0b1020'/><stop offset='.55' stop-color='#27375f'/><stop offset='1' stop-color='#141d39'/></linearGradient>{G}</defs>
<path d='M0 0H240V8Q120 96 0 8Z' fill='url(#n)'/>
<path d='M14 6Q120 70 226 6' fill='none' stroke='#060912' stroke-opacity='.5' stroke-width='2'/>
<path d='M36 4Q120 46 204 4' fill='none' stroke='#445995' stroke-opacity='.4' stroke-width='1.5'/>
<path d='M0 8Q120 96 240 8' fill='none' stroke='url(#g)' stroke-width='4'/>
<rect width='240' height='4' fill='url(#g)'/>
<circle cx='0' cy='11' r='5' fill='#e3c786'/><circle cx='240' cy='11' r='5' fill='#e3c786'/></svg>"""
PIL=f"""<svg {X} width='40' height='120' viewBox='0 0 40 120'><rect width='40' height='120' fill='#0c1120'/>
<g fill='none' stroke='#c8a55e'><path d='M6 0V120M34 0V120' stroke-width='1.4'/><path d='M11 0V120M29 0V120' stroke-width='.7' stroke-opacity='.6'/>
<path d='M11 14L20 26L29 14M11 24L20 36L29 24M20 48L28 60L20 72L12 60ZM11 106L20 94L29 106M11 96L20 84L29 96' stroke-width='1.1'/></g>
<path d='M20 55L23.500 60L20 65L16.500 60Z' fill='#f1dfae'/></svg>"""
ASSETS=dict(CTL=CTL,CTR=CTR,CBL=CBL,CBR=CBR,FANL=FANL,FANR=FANR,DIA=DIA,STEP=STEP,TIEL=TIEL,TIER=TIER,SWAG=SWAG,PIL=PIL)

DISPLAY=dict(stack='"Oswald","Arial Narrow","Impact",sans-serif',name='Oswald',pkg='oswald',dw=500,g='Oswald:wght@500')
BODY=dict(stack='"Lato","Segoe UI","Helvetica Neue",Arial,sans-serif',name='Lato',pkg='lato',g='Lato:wght@400;700')
FONT_FILES=['oswald-latin-500-normal.woff2','oswald-latin-ext-500-normal.woff2','lato-latin-400-normal.woff2','lato-latin-ext-400-normal.woff2','lato-latin-700-normal.woff2','lato-latin-ext-700-normal.woff2']
FONT_CSS="""@font-face{font-family:'Oswald';font-style:normal;font-weight:500;font-display:swap;src:url(__FONTDIR__oswald-latin-ext-500-normal.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Oswald';font-style:normal;font-weight:500;font-display:swap;src:url(__FONTDIR__oswald-latin-500-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Lato';font-style:normal;font-weight:400;font-display:swap;src:url(__FONTDIR__lato-latin-ext-400-normal.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Lato';font-style:normal;font-weight:400;font-display:swap;src:url(__FONTDIR__lato-latin-400-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Lato';font-style:normal;font-weight:700;font-display:swap;src:url(__FONTDIR__lato-latin-ext-700-normal.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Lato';font-style:normal;font-weight:700;font-display:swap;src:url(__FONTDIR__lato-latin-700-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}"""
LISTINGS_RX=r'<script type="application/json" id="listings">.*?</script>'
TITLE_PUBLIC='Places, Please! Live Shows in North Louisiana and El Dorado'
DESC='Free guide to live theatre, opera, ballet, symphony and concerts in north Louisiana and El Dorado, Arkansas, with dates, times, venues and tickets.'
def head_public(site):
    return f"""<meta name="description" content="{DESC}">
<link rel="canonical" href="{site}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Places, Please!">
<meta property="og:title" content="Places, Please! What's on stage in north Louisiana and El Dorado">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{site}/">
<meta property="og:image" content="{site}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Places, Please! in gold Art Deco lettering above a navy stage with gold-trimmed curtains and performers in silhouette.">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0f1c">
<meta name="msvalidate.01" content="743302048D88CA1993974CBB52CD3554">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/oswald-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/lato-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<script data-goatcounter="https://placesplease.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
"""
def styled_template():
    t=(HERE/TEMPLATE).read_text()
    for k,v in ASSETS.items(): t=t.replace('__'+k+'__',uri(v))
    for k,v in (('__DISPLAY__',DISPLAY['stack']),('__BODY__',BODY['stack']),('__DW__',str(DISPLAY['dw']))): t=t.replace(k,v)
    return t
def compose(listings_html, mode, site=''):
    """Return the finished page. mode is 'public' (fonts served from fonts/) or 'artifact' (Google-hosted fonts)."""
    t=(HERE/TEMPLATE).read_text()
    m=re.search(LISTINGS_RX,listings_html,re.S); assert m,'no listings block found'
    for k,v in ASSETS.items():
        key='__'+k+'__'; assert key in t,key; t=t.replace(key,uri(v))
    for k,v in (('__DISPLAY__',DISPLAY['stack']),('__BODY__',BODY['stack']),('__DW__',str(DISPLAY['dw']))):
        assert t.count(k)==1,(k,t.count(k)); t=t.replace(k,v)
    if mode=='public':
        title,head,fonts=TITLE_PUBLIC,head_public(site.rstrip('/')),'<style>\n'+FONT_CSS.replace('__FONTDIR__','fonts/')+'\n</style>'
    else:
        title,head='Places, Please!',''
        fonts=('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
               f'<link href="https://fonts.googleapis.com/css2?family={BODY["g"]}&family={DISPLAY["g"]}&display=swap" rel="stylesheet">')
    left=re.findall(r'__[A-Z]+__',t); assert sorted(left)==['__FONTS__','__HEAD__','__JSONLD__','__LISTINGS__','__TITLE__','__TOWNLINKS__'],left
    if mode!='public': t=t.replace('__JSONLD__','').replace('__TOWNLINKS__','')
    return t.replace('__TITLE__',title).replace('__HEAD__',head).replace('__FONTS__',fonts).replace('__LISTINGS__',m.group(0))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--mode',choices=['public','artifact'],default='public')
    ap.add_argument('--listings',help='an existing copy of the page to take the listings from (default: the output file)')
    ap.add_argument('--out',default=str(HERE.parent/'index.html'))
    ap.add_argument('--site',default='https://placesplease.github.io',help='public address, used for the share-preview tags')
    a=ap.parse_args()
    src=pathlib.Path(a.listings or a.out)
    page=compose(src.read_text(),a.mode,a.site)
    out=pathlib.Path(a.out)
    if a.mode=='public':
        # Event data, the town and venue pages, their stylesheet and the sitemap (see pages.py).
        import pages
        root=out.parent; site=a.site.rstrip('/')
        shows,towns,order,entries,stamp,old=pages.generate(page,site,root)
        page=page.replace('__JSONLD__',pages.events_block(shows,site)).replace('__TOWNLINKS__',pages.town_links(towns,order))
        css=pages.make_css(styled_template(),FONT_CSS.replace('__FONTDIR__','/fonts/'))
        cf=root/'pages.css'
        if not cf.exists() or cf.read_text()!=css: cf.write_text(css)
        home_changed=not out.exists() or out.read_text()!=page
        pages.write_sitemap(root,site,entries,home_changed,stamp,old)
    if not out.exists() or out.read_text()!=page: out.write_text(page)
    print(a.out,len(page.encode()),'bytes,',a.mode)
