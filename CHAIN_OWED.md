# CHAIN OWED — Verb Conjugator (built 7 Dec 2026; LIVE since — see REVIEW_11DEC.md)

> Update 11 Dec 2026: GitHub repo + Cloudflare Pages are done and the site
> is live at https://verb-conjugator.pages.dev. Still owed from the list
> below: Adsterra registration/keys (none in the 9 Dec inventory), GA4
> property; GSC/Bing submission state to confirm in console.

Site is fully built and verified locally (1,532 pages, 500 verbs × 3
languages). It is **not live yet**. Remaining chain, in order — all steps
need Imad's signed-in Chrome session (GitHub repo creation is not possible
with the fleet PAT; Cloudflare/Vercel consoles need the account session):

1. **GitHub**: create repo `imadu020/verb-conjugator` (public), push `main`.
2. **Cloudflare Pages**: create project from that repo — production branch
   `main`, framework preset **None**, build command **empty**, build output
   directory `/`. Expected URL: https://verb-conjugator.pages.dev
3. **IndexNow**: run `python3 tools/submit_indexnow.py` (key file
   `e4b78010d9e2309515dc505f455ec35e.txt` already in repo root).
4. **Google Search Console**: add property, submit sitemap.xml.
5. **Bing Webmaster**: add site, submit sitemap.xml.
6. **GA4**: create property under account 417567704, paste the measurement
   tag into `build.py` head (fleet pattern), rebuild, redeploy.
7. **Adsterra**: register verb-conjugator.pages.dev, adult OFF, create
   Native + 300×250 + 728×90 + labelled Smartlink units, paste invoke keys
   into `assets/js/ads.js` ADS_CONFIG (slots already in place; NO popunder,
   NO social bar), rebuild, redeploy.
8. **WebMint hub**: add the Verb Conjugator card to webmintpk.pages.dev.
9. **Sibling directories**: add Verb Conjugator to the fleet directory
   footers of the sibling sites at their next rebuilds (it is already in
   this site's own directory under "Everyday Tools").

Until the chain runs, ads slots stay empty by design (the loader removes
them) and the site carries the fleet-shared GSC/Bing verification metas.
