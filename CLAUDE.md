# SportsKeen (sportskeen.com)

Sports news site. Main goal: Google AdSense approval (first rejected for "low-value content"), then Google Ad Manager.

## Stack
- Node/Express (`server.js`, port 3000) serves JSON articles from `content/articles/` and static files from `public/`.
- Hosted on Render (paid low-cost tier), auto-deploys on push to `main` (github.com/STprojectX/sportskeen). UptimeRobot pings it to keep it awake.
- Article URLs: `article.html?id=<filename-without-.json>`. Sport pages: `sport.html?sport=<Sport>`.
- `article.html` and `sport.html` set their canonical tag with an inline script in `<head>` that includes the query param. Keep it that way: a static canonical made Google skip 129 pages.
- Article and sport pages load their text from `/api` in the browser. Never `Disallow: /api` in `robots.txt`: Googlebot would render the pages empty. `/api` responses send `X-Robots-Tag: noindex` instead (fixed 2026-12-17).
- `public/ads.txt`: `google.com, pub-4070214681861034, DIRECT, f08c47fec0942fa0`

## Publishing articles
Usually 8 per session, one each: Football, Cricket, F1, Tennis, Basketball, Rugby, Golf, Athletics.

JSON fields: `id` (same as filename), `title`, `summary`, `content` (paragraphs separated by `\n\n`), `sport`, `author` ("SportsKeen <Sport>"), `pubDate` (YYYY-MM-DD), `image`, `imageAlt`, `imageCredit`, `imageSource`, `tags`, `original: true`, `source: "SportsKeen"`, `editorial` (the SPORTSKEEN TAKE).

Images (from 2026-12-19):
- Use a relevant Wikimedia Commons photo of the player, team or venue in the story, not a generic stock photo. Find one with `python3 tools/commons_image.py "<player or venue>"`; it returns only CC0, public domain, CC BY and CC BY-SA images, with `image`, `imageCredit` and `imageSource` ready to paste.
- Always set `imageCredit` and `imageSource` (the licence requires the credit; the article page shows it on the photo) and a descriptive `imageAlt` saying who and where, from the Commons description. Don't claim the photo is from the event in the story unless it is.
- Never copy photos from news sites or agencies. If nothing relevant is on Commons, use a broader search (team, venue, competition) before falling back to a stock image.

Editorial rules:
- Never use em dashes.
- Must not read as AI-written or as a plain summary. Add real analysis and context.
- Every article needs an `editorial` (SPORTSKEEN TAKE) section with an opinion.

After adding articles, add each one to `public/sitemap.xml` (it is static, not generated).

## Open items (as of 2026-12-16)
- Search Console: the canonical fix was deployed on 2026-12-13 and "Validate Fix" was clicked. Watch the indexed page count rise.
- Re-apply to AdSense once roughly 50+ pages are indexed (target late Dec 2026 or early Jan 2027).
- `www.sportskeen.com` SSL/redirect still needs setting up in Render.
- Fortinet site recategorisation request may still be pending.
