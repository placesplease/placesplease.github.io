# Places, Please!

A free guide to live theatre, opera, ballet, symphony and concerts across north Louisiana and El Dorado, Arkansas.

Live site: https://placesplease.github.io/

## What is here

| File | What it is |
| --- | --- |
| `index.html` | The whole site: one page with the listings inside it. |
| `fonts/` | The two typefaces the page uses (Oswald and Lato), with their licences. |
| `og.png` | The picture Facebook, Instagram and others show when the link is shared. |
| `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png` | The small icon for browser tabs and phone home screens. |
| `404.html` | The page shown for an address that does not exist. |
| `robots.txt`, `sitemap.xml` | Tell search engines where the site is. |
| `0bdd0f3e7919b5a7b8e66d09df5c24d3.txt` | Proves to IndexNow (Bing and others) that the site is ours. Keep it. |
| `.github/workflows/indexnow.yml` | Rebuilds the town and venue pages, then tells IndexNow search engines only about pages whose listings changed. |
| `src/` | The template and the scripts that put `index.html` together, plus `page-state.json`, the record of when each page's listings last changed. |

## How the listings are kept

The listings live inside `index.html`, in the block that starts with
`<script type="application/json" id="listings">`. There is one group, show or note per line.
Every listing links to the page it was found on and carries the date it was last checked.
The page hides a show by itself once its last date has passed.

To change a listing, edit its line in that block. Nothing else needs rebuilding.

## Visitor counter

The page loads GoatCounter (no cookies, no personal data). Visits show on the dashboard at
https://placesplease.goatcounter.com.

## Changing the design

Edit `src/template.html`, then run `python3 src/build.py`. The script copies the listings block
from the current `index.html` unchanged and writes the page again.

## Credits

Typefaces: Oswald (The Oswald Project Authors) and Lato (Łukasz Dziedzic), both under the SIL Open Font
License; the licence texts are in `fonts/`. The curtain, sunbursts and emblems are drawn in code for this site.
