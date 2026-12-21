# Places, Please! — notes for Claude

A free guide to live theatre, opera, ballet, symphony and concerts across north Louisiana and
El Dorado, Arkansas. Live at https://placesplease.github.io/. Background: @README.md

This file is Claude's memory for this site. It is loaded at the start of every session that has
this repository attached. When the owner corrects you or states a lasting preference, add it
under "Owner's standing preferences" and commit it, so the next session knows.

This repository is public and this file is served on the live site. Never put anything private in it.

## How the site works

- Plain static site on GitHub Pages, served straight from `main`. **A push to `main` is live
  within minutes.** There is no staging copy.
- The listings are the source of truth. They sit inside `index.html`, in the block that starts
  `<script type="application/json" id="listings">`, one group, show or note per line.
- To change a listing, edit its line in that block and nothing else.
- To change the design, edit `src/template.html`, then run `python3 src/build.py`. The script
  carries the listings block over unchanged.
- `src/build.py` (which calls `src/pages.py`) generates `towns/`, `venues/`, `pages.css`,
  `sitemap.xml`, `src/page-state.json` and the event data in `index.html`. **Never edit those by
  hand**; change the listings or the scripts and rebuild.
- `src/page-state.json` holds a fingerprint of each page's own listings and the date they last
  changed. A page gets a new sitemap date, and is announced to Bing through IndexNow, only when that
  fingerprint changes: a show added, edited, cancelled or over. A newer "Checked" date or another
  town's count of listings does not count. Keep it that way: every announced page uses up crawl
  quota, and Bing wants sitemap dates to mean a real change.
- The workflow `.github/workflows/indexnow.yml` rebuilds on every push that touches `index.html`
  or `src/`, and once a day, and commits the result to `main` as "Places, Please!". So `main`
  moves on its own: pull before you start work and before you push.

## Rules for listings

- Every listing links to the page it was found on and carries the date it was last checked.
  Keep both when adding or editing one, and update the date when you re-verify.
- Never invent or guess a date, venue, time or price. If the source is unclear, say so in the
  listing's "check before you go" note. Such listings are deliberately left out of the event
  data sent to search engines.
- The page hides a show by itself once its last date has passed.

## Do not remove

- `0bdd0f3e7919b5a7b8e66d09df5c24d3.txt` (IndexNow ownership key)
- `google50ff8d7b96dda287.html` (Google Search Console ownership)
- `.nojekyll`, `robots.txt`, the GoatCounter tag in the page

## Before pushing

Run `python3 src/build.py` and check `git status`: it should print the page size and change only
files that follow from your edit.

## Owner's standing preferences

- Re-check Facebook and Instagram sources (and small-town groups that post only there) through
  Claude in Chrome when it is available. Read-only: never sign in or out, post, comment, like,
  follow, join, share, message or RSVP. A show found only there gets a check-before-you-go note.
  (Stated December 13, 2026.)
- Candlelight concerts (the touring candlelit tribute series) are in scope. When one is found only
  on a community calendar, it gets a check-before-you-go note. (Stated December 20, 2026.)
- A gospel concert at a theatre or arts venue counts as a concert, even when the ticket seller
  files it as "religious". (Stated December 20, 2026.)
- Ticketed public finals of a choir competition count as a choral performance; the earlier
  competition rounds do not need their own listing. (Stated December 20, 2026.)
- Keep Chris Janson's Murphy Arts District concert (El Dorado) off the page until the MAD calendar
  and its Eventbrite ticket page give the same date. In December 2026 they said Mar 6 and
  Feb 19, 2027. (Stated December 20, 2026.)
