# Brief: English copies of the Academy course and wiki pages

Work in `C:\Users\rickd\Documents\GitHub\website\.worktrees\rekenrapport` (git worktree; never commit, push or run git stash; do not edit `sitemap.xml`, `wiki/index.html` or `academy/index.html`).

For each Dutch page `X/index.html` create `en/X/index.html`, following the existing pattern of `academy/bouwtekeningen/index.html` (Dutch) and `en/academy/bouwtekeningen/index.html` (English) — compare them first and copy what differs:
- `<html lang="en">`, canonical and `og:url` on `https://open-aec.com/en/...`, `og:locale en_GB`, `<meta name="i18n-static" content="en">`, the hreflang trio unchanged (nl, en, x-default→en), JSON-LD with `inLanguage` en and `/en/` URLs.
- Nav and footer: take them from `en/academy/bouwtekeningen/index.html`; language switcher NL → the Dutch page, EN active.
- Internal links: to `/en/...` when that page exists or is in this batch of English pages: `/en/academy/rekenrapport/` and `/en/wiki/<slug>/` for every slug under `wiki/` except `tekeningstandaard` (all of them are being translated now, so link them). Other links keep their Dutch path.
- Translate all visible text, title, description, OG/Twitter text, alt texts, aria-labels, figure captions, text inside inline SVG, table contents, quiz questions/answers/feedback and user-facing strings in inline scripts. Keep IDs, classes, data attributes, storage keys and scoring unchanged.
- Keep `?v=` queries identical; load `/shared/i18n.js` last like the English reference page.

Writing: clear international English, sentence case headings, short sentences, same meaning, nothing added or left out. Keep Dutch names of Dutch regulations and documents and add a short English gloss the first time (Besluit bouwwerken leefomgeving (Bbl), the Dutch building regulations; NEN-EN … with the Dutch national annex; DNR 2025; Wkb; BAG-viewer; NAP). Keep Dutch terms that appear as labels in the example report (for example chapter names of the report shown as examples) in Dutch with the English in brackets where helpful. Units and decimal commas: use decimal points in English running text, but keep values inside quoted Dutch report wording as they are. Never introduce names of commercial calculation or competitor software. Use they/them for people.

Check each page: serve the worktree with `npx serve -l <free port>`, load the English page, no console errors, no Dutch left in visible text (except deliberate Dutch names), then stop the server. Run `git add -N` on new files and `node --test scripts/check-seo-basics.test.js`.

Report: files created, anything you were unsure about.
