# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The OpenAEC Foundation website (https://open-aec.com) — ~47 pages of hand-written static HTML/CSS/JS. **No build step, no `package.json`, no framework, no bundler.** Node is used only for a set of generator scripts under `scripts/`. Deploy is rsync to `/var/www/open-aec.com` on push to `main` (`.github/workflows/deploy.yml`). Everything generated is committed — `.gitignore` contains only `.worktrees/`.

`README.md` is badly stale (says 16 repos, NL/EN only, GitHub Pages). Do not trust it as a spec.

## Commands

Serve locally (the `.claude/launch.json` entry is named `website`, `npx serve` on port 4500):

```bash
npx serve
```

Refresh all GitHub-derived data (stats, news, downloads, homepage chips, api, md mirrors) and commit:

```bash
node scripts/update-website.js
```

Add `--no-commit` to skip the commit. Requires `GITHUB_TOKEN` in the environment (60 vs 5000 req/h). The 7 steps and their read/write dependencies are documented in `.claude/skills/update-website/SKILL.md` — run them individually only in that order.

### Tests

There is no test runner. These four checker scripts are the test suite; the release-note generator check also runs in the daily update workflow. Run all four by hand after touching the homepage, a product page, or the generators:

```bash
node scripts/check-open-pile-plan-studio.js && node scripts/check-homepage-catalog-product-pages.js && node scripts/check-release-timeline.js && node scripts/check-release-notes-generator.js
```

They use `node:assert/strict` and fail with a Dutch message. `check-open-pile-plan-studio.js` doubles as the executable checklist for adding a new tool (see below). `check-homepage-catalog-product-pages.js` pins several literal CSS colour values in `bim-validator/index.html` and the exact screenshot order in Open Speech Studio — those assertions are deliberate, not accidental. `check-release-timeline.js` guards the release timeline on the Open Planner Studio page: the placeholder mode, the static pre-render, the highlights contract and the join with `data/release-notes/`. `check-release-notes-generator.js` covers release bodies with Windows line endings and the `RELEASE_NOTES.md` fallback.

Product pages follow one standard of 9 blocks (head, sticky in-page nav, features, download, what's new, FAQ, technology, release notes, closing panel), described in the OpenAEC-Blueprint repo (`templates/productpagina-standaard.md`, template `templates/productpagina.html`); `open-planner-studio/index.html` is the reference. The shared parts are `shared/productpagina.css` and `shared/productpagina.js` (prefix `pp-`). `node scripts/check-product-pages.js` prints which blocks each app page has and fails when a page that loads `productpagina.css` (i.e. one that has been converted) misses a required block or has them out of order. Convert pages one at a time; do not build page-local variants of these parts.

Download buttons must start the download, never open a GitHub release page. Use `<a href="<direct installer URL>" data-gh-download="owner/repo">` (optionally `data-platform="windows"` etc.) and load `/shared/downloads.js`: the baked-in href is the no-JS fallback, the script swaps in the newest release and the file for the visitor's OS. `node --test scripts/check-direct-downloads.test.js` guards this site-wide (plus the older `check-pile-plan-downloads.test.js` for Pile Plan Studio's own script).

## Architecture

### Two name spaces per tool

Every tool has a **page slug** and a **GitHub repo name**, and they usually differ (`open-pile-plan-studio` vs `pile-plan-studio`). Slug is used for the directory, `meta[name=i18n-page]`, `shared/translations/*`, `md/*.md`, and the `id` in `api/tools.json`. Repo name is used for `data-repo`, `data-release-notes`, `data/release-notes/*.json`, and the repo lists inside the generator scripts. `build-homepage-stats.js` lowercases repo names when matching; everything else preserves casing.

### i18n — two separate engines

IFCCAD has static NL/EN/FR/TR/ES/DE pages. Run `node scripts/check-ifccad-languages.js` as an additional check after changing IFCCAD content or translations. It checks dictionary completeness, rendered content, language links, canonical/hreflang, sitemap entries and the localized IFCX cross-links. Keep `shared/translations/ifccad*.json` synchronized with `ifccad/index.html`; generate language pages with `build-i18n-pages.js`, followed by `build-schema.js`.

Six languages: nl (the literal HTML text), **en (the default for visitors)**, fr, tr, es, de (German, formal "Sie"). Preference in `localStorage` under `openaec-lang`; without a stored choice a page shows English, whatever the browser language. `x-default` points at `/en/`. `build-i18n-pages.js` bakes every translatable page into `/en/`, `/fr/`, `/tr/`, `/es/` and `/de/`, with `hreflang` links and sitemap entries; the language list is `LANGS` in that script. Adding a language means: `<slug>.<lang>.json` for every page, a `<lang>` object in the homepage, `data-i18n-<lang>` attributes in `shared/nav.html`, `shared/footer.html` and `404.html`, a button in the language switcher, the dictionaries in `shared/feedback.js`, `shared/productpagina.js`, `shared/release-notes.js` and `shared/opds-functies.js`, `title_<lang>`/`description_<lang>` in `data/manual-news.json`, and the language lists in the scripts and tests. `node scripts/check-translation-parity.js <lang>` compares each `<slug>.<lang>.json` with the English file on keys, HTML tags and placeholders.

- **Subpages** use `shared/i18n.js`. A page declares `<meta name="i18n-page" content="<slug>">`; translations load from `/shared/translations/<slug>.json` (EN) and `<slug>.fr.json` / `.tr.json` / `.es.json` / `.de.json` (with EN fallback). Nodes carry `data-i18n="dotted.key"`, attributes use `data-i18n-attr`. NL originals are cached into `data-i18n-nl` on first switch. Without the meta tag only inline-attribute translation runs.
- **The homepage does not use it.** `index.html` has a self-contained inline `const translations = { nl, en, fr, tr, es, de }` plus its own `detectLang()`/`i18n` object. Adding a tool means adding `tools.items.<camelKey>` to **all six** objects — the pile-plan checker asserts exactly 6 occurrences of the key. The alt texts of the card screenshots have no `data-i18n`; their translations live in `data/homepage-alts.json`, keyed by image path, and `build-i18n-pages.js` applies them to the language copies.
- Nav links use inline `data-i18n-en` / `-fr` / `-tr` / `-es` / `-de` attributes in `shared/nav.html`, not JSON.

`shared/nav.js` fetches and injects `shared/nav.html` into `#shared-nav` (auto-creating the placeholder if absent), then dispatches a `nav:loaded` CustomEvent; `shared/i18n.js` listens for it to translate the late-injected nav. There is no MutationObserver — deliberately.

### Product page skeleton

`<tool-slug>/index.html`, `<html lang="nl">`, head order: charset → viewport → title → description → `meta name="i18n-page"` → favicon → `/shared/style.css` → inline `SoftwareApplication` JSON-LD → page-local `<style>` block. Body: `#shared-nav` + `nav.js` → `<main id="main">` → `.page-header` → `.section` blocks → `<div data-release-notes="<repo-name>">` + `release-notes.js` → `</main>` → `.footer.page-footer` → page scripts → **`shared/i18n.js` last**. `node --test scripts/check-seo-basics.test.js` guards one title, a description, a canonical, one H1 and one `<main>` per page, and that every sitemap URL is a committed page. `build-i18n-pages.js` only lists a language URL in the sitemap when the Dutch page is in it, so a page that is not published yet stays out.

Shared scripts are loaded with a uniform cache-bust query `?v=20260603` across all pages. Bump it everywhere or nowhere.

**Canonical host is the apex `https://open-aec.com`** — not `www`. Every page carries `<link rel="canonical">`, a full Open Graph + Twitter block, and the `rel="alternate"` pair pointing at `/llms.txt` and `/api/tools.json`, injected directly after the `<meta name="description">`. Keep that block when editing a head; a new page must get one too. `og:image` must be a raster (PNG/JPEG ≥1200×630) — LinkedIn, X, Slack and WhatsApp all reject SVG. Pages with no screenshot omit `og:image` and use `twitter:card: summary` instead of `summary_large_image`.

Note the apex/www duplication is only half-fixed in this repo: both hosts still serve HTTP 200 from the same nginx. The 301 from `www` to apex lives in the server config, outside this repo.

There is still no `hreflang` anywhere — language is a client-side toggle with no per-language URLs, so only the Dutch text is crawlable.

### Homepage tool cards

The grid opens on the `AECI` filter (cards with A, E, C or I). `All` adds the general tools (`data-categories="COMMON"`: Office, Paint, Speech, OpenAEC Browser) and the international standards (`STD`: IFCCAD, IFCX), which each have their own filter too. Cards that are not out yet carry `is-soon` and a corner ribbon (`.tool-ribbon`). Cards tagged `NL` are normally shown only under Nederlandse normen. A general-purpose tool that also supports Dutch standards can use `data-catalog="general"` to remain listed under All and its A/E/C/I categories as well as NL. Pile Plan Studio uses this exception. Run `node --test scripts/check-ecosystem-filters.test.js` after changing category filtering or these card attributes.

`<article class="tool-card" data-repo="…" data-categories="A|E|C|I">` in `index.html`. The `<div class="tool-stats">` chips are **generated** — `build-homepage-stats.js` regex-matches each card and re-inserts the block immediately after the `<p data-i18n="tools.items.*.desc">`, so that `<p>` and its exact attribute must survive any edit. Never hand-edit `tool-stats`. `data-repo="OpenCADStudio"` is deliberately skipped (that card self-updates in the browser). Stat chips are bilingual via CSS (`.lang-nl` / `.lang-en`), not JS.

**The card order is generated too.** `build-ecosystem-order.js` sorts the cards in the `tools-grid` by a maturity (66%) + activity (34%) score — downloads alone are 30%, GitHub stars 10% — computed from `data/stats.json`, `data/downloads.json` and `data/release-notes/*.json`, and writes the same order into `index.html` and all five `<lang>/index.html` copies. Cards are keyed by `data-i18n="tools.items.<key>.title"`, so every card needs that attribute. Fixed positions live in `PINNED`: Open CAD Studio at 1 (the featured tool), Open Infra Studio at 2 (an extension of Open CAD Studio), Open CalcSheet Studio at 5 and Y-app at 6 (both private repos, so too little public data for a fair score); the other cards fill the remaining slots by score, and cards with no measurable data land at the bottom. Scores are computed against the timestamp inside the data files, not the wall clock, so re-running without fresh data is a no-op. Hand-editing the order is pointless — the next pipeline run undoes it. Change `PINNED`, `BOTTOM`, `WEIGHTS` or `SKIP_DOWNLOADS` in the script instead. `BOTTOM` holds cards that stay last whatever their score (Open Speech Studio). `SKIP_DOWNLOADS` holds Y-app: it is a private repo, so its download count only reflects people with repo access and the daily workflow cannot read it at all (404). While Y-app is pinned this only affects its printed score, not its position. Missing data drops out of the weighting rather than scoring zero, so a card whose repo is absent from `TOOL_REPOS` in `generate-downloads.js` is shielded from the download weight and floats up — keep that list complete for every homepage card.


Release versions in homepage cards, the API and Markdown mirrors use the newer dated metadata from `data/stats.json` and `data/release-notes/<repo>.json`, through `currentReleaseMetadata` in `build-markdown-mirrors.js`. Current-release-only mirrors exclude older archive links when download data predates the latest release; the release-page link remains available.
### Generated vs hand-written

Generated (committed, never hand-edit): `data/stats.json`, `data/news.json`, `data/downloads.json`, `data/download-trends.json`, `data/release-notes/*`, `data/release-highlights/*`, `data/history*/`, `api/tools.json`, `md/*`, and the `tool-stats` chips **plus the card order** inside `index.html`.

Hand-written: `llms.txt` (an *input* to `build-markdown-mirrors.js`), `robots.txt`, `sitemap.xml` (adding a page means adding a `<url>` entry manually — the checker enforces it), `data/manual-news.json`, and the `TOOLS` array in `build-tools-api.js`.

News feed: `nieuws/index.html` merges `manual-news.json` (editorial, NL fields plus `_en`/`_fr`/`_tr` suffixed variants) ahead of the generated `news.json`, and filters out anything matching `/nightly/i`. Long-form articles live at `nieuws/<slug>/index.html` with `NewsArticle` JSON-LD; nothing links them into the feed automatically — add a `manual-news.json` entry pointing at the path.

### Design system

`shared/style.css` defines the tokens — use them rather than raw hex for anything brand-related: `--amber #D97706`, `--deep-forge #36363E`, `--signal-orange #EA580C`, `--warm-gold #F59E0B`, `--blueprint-white #FAFAF9`, `--concrete`, `--night-build`, `--success/--error/--info`; `--font-heading` (Space Grotesk) / `--font-body` (Inter) / `--font-code` (JetBrains Mono); `--sp-1…--sp-24`; `--radius-sm/md/lg/full`; `--shadow-sm/md/lg`; `--gradient-accent` (applied as `border-image: var(--gradient-accent) 1` for the 3px accent rule). House classes: `.section-label`, `.btn` + `.btn-primary/-secondary/-ghost/-dark`, `.card`, `.badge`, `.container`, `.section`/`.section-alt`/`.section-dark`, `.grid-2/-3/-4`. One breakpoint: `@media (max-width: 768px)`.

## Adding a new tool

`scripts/check-open-pile-plan-studio.js` is the definitive checklist. All of these must be touched:

1. `<tool-slug>/index.html` product page
2. `index.html`: tool card with `data-repo`, product-page link, live-demo link, Schema.org `name`, and the `tools.items.<key>` entry in **all six** language objects
3. `shared/translations/<slug>.json` + `.fr.json` + `.tr.json` + `.es.json` + `.de.json` (all must parse)
4. `sitemap.xml` entry
5. Repo name added to `scripts/generate-downloads.js` and `scripts/generate-release-notes.js`
6. `data/release-notes/<repo>.json` (may be empty)
7. `id: '<slug>'` in `scripts/build-tools-api.js` and `scripts/build-markdown-mirrors.js`
8. `'<repo>':` in the `CATS` map of `scripts/add-category-tags.js` (a one-off maintenance script, not part of the update pipeline)
9. Regenerate so `api/tools.json`, `md/<slug>.md` and `md/index.json` pick it up

Where you drop the new card in the grid does not matter — `build-ecosystem-order.js` sorts it into place on the next run. It does need a `data-i18n="tools.items.<key>.title"` attribute, or the script throws.

When changing a tool description, update **all four** locations: the `<p data-i18n>` in the HTML body, the NL translation object, the EN translation object, and the Schema.org JSON-LD.

Removing a tool from the homepage ≠ deleting it. `open-energy-studio`, `open-2d-studio`, `openaec-cloud`, `openaec-docs` are retired from the catalog but keep their product pages and `api/tools.json` entries — the checker enforces exactly that.

## Notes

- `docs/superpowers/specs/` and `docs/superpowers/plans/` hold the design docs for recent features; read the matching one before changing anything the checkers guard.
- Job titles and photos of the OpenAEC Studio team (`structuur/` and `over-ons.html`) come from the ERP: `node scripts/sync-team-from-erp.js` (`--check` for a dry run; needs `OPENAEC_ERP` and `OPENAEC_ERPKEY`), then `build-i18n-pages.js` and `build-schema.js`. It is run by hand, never adds or removes people, and only uses public ERP files. New job titles need translations in its `TITLES` map. The bios (`.member-desc`) are hidden on both pages by one CSS rule in the page `<style>` block; remove that rule to bring them back.
- `404.html` is the error page. It is `noindex`, deliberately has no `data-i18n="…"` attributes (so `build-i18n-pages.js` skips it and it stays out of the sitemap) and translates through inline `data-i18n-<lang>` attributes like the nav. `build-schema.js` skips every `noindex` page. It only takes effect once nginx has `error_page 404 /404.html;` (`deploy/error-pages.conf`, server config outside this repo). All its paths must stay absolute.
- Favicons: `/favicon.ico` (16/32/48 PNG-in-ICO) and `/apple-touch-icon.png` (180×180) are rendered from `shared/assets/logo/openaec-symbol-v2-transparent.svg`; every page links both next to the SVG icon.
- On mobile, `shared/style.css` gives tables a `min-width: 600px` only inside a scroll container (`.table-wrapper`, `.table-scroll`, `.comparison-wrap` or an inline `overflow-x`). Put a wide table in one of those; a bare table must fit the screen.
- `openaec-website.jsx` is an unused React prototype, excluded from deploy. `PROMPTS.md` is a chronological log of user prompts, not documentation.
- `open-calcsheet-studio/` and `open-calc-studio/` are two different tools. `open-calculations-studio/` and its language versions only hold a `noindex` redirect to the new address; the hostname `open-calculations-studio.open-aec.com`, the screenshot filename, and the key `openCalculations` deliberately keep the old form. Since v2026.45.0 (2026-11-03) the app is released from the public repo `Open-CalcSheet-Studio`; the old `Open-Calculations-Studio` is private and no longer referenced.
- `nijmegen/` is an **unlisted** page (a static 3D-viewer build): `noindex` meta, no inbound links, not in `sitemap.xml`, and listed in the `SKIP_DIRS` of every page-scanning script (`build-i18n-pages`, `build-nav-static`, `build-schema`, `build-release-notes-static`, `build-figures`). Keep it that way — a missing skip would translate it, add it to the sitemap or inject nav. Its `model/core.glb` is stored as `core.glb.partNN` (<45 MiB each, GitHub rejects files >100 MB); an inline fetch shim in `nijmegen/index.html` streams the parts back as one response. Re-split and update the shim's `size`/`parts` when the model changes. The compiled viewer bundle is patched so planting is off on load (`vegetation:!1` in the default layer object `const kh={…}` in `assets/index-*.js`); reapply that after dropping in a new viewer build.
- The version table on `open-infra-studio/` and the versions, links and sizes in its install texts are generated: `generate-infra-compat.js` writes `data/infra-compat.json` from the releases (the plugin API from `plugin.toml` at the tag, the Open CAD Studio tag matching the `ocs_plugin_api` revision in `Cargo.toml`) and `build-infra-versions.js` writes the pages and translation files. Both run in the daily update. `node --test scripts/check-infra-versions.test.js` guards this.
- `wiki/regelgeving/` is generated by `scripts/build-regelgeving.js` (`--offline` uses the committed law data; a second run must write 0 files). The practical handbook under `wiki/regelgeving/praktijk/` comes from `content/bbl-praktijk/*.html` (Dutch only) via `scripts/regelgeving/praktijk.js`: edit those source files, never the pages. Use `[[4.26]]` to link an article and `{{4.26|0,8 m}}` or `{{4.146|10|10%}}` for a value; the build stops when the article does not exist or does not contain the value. Single letters such as fire classes match almost anything, and numbers inside the SVG drawings and examples are not checked, so verify those by hand after an amendment. Photos are one line, `<!--foto: name.jpg | alt | caption-->`, with the file in `shared/assets/wiki-fotos/` and maker and licence in `data/wiki-fotos.json`; the build stops when one is missing.
- `socials/` is the link page behind the printed QR code (the QR files themselves are not part of the site). The code encodes `https://open-aec.com/socials/` directly, so **never rename or remove `/socials/`**; if it ever has to move, keep a 301 from the old address in the nginx config. The page has no shared nav (it is a phone-first link page), shows OpenAEC and 3BM in their own house styles. Contact goes through **info@open-aec.com** (one mail card); the personal contact cards (`socials/*.vcf`) were removed on 2026-10-30. `node --test scripts/check-socials-qr.test.js` guards the page and any `.vcf` it links; if a vCard returns, nginx must serve `.vcf` as `text/vcard` (the removed `deploy/vcard.conf` in git history has the snippet).
- Goal of the OpenAEC Academy: make all knowledge of the Dutch construction sector available in one central place, open source, with matching courses so young people can train for a future full of building knowledge. It is stated on `/academy/` and `/en/academy/` (`.ac-goal`); weigh new Academy, wiki and library work against it. The Academy has three parts: Learn (`/academy/`), Wiki (`/wiki/`) and Library (`/academy/bibliotheek/`); the tabs come from `scripts/academy-tabs.js`. Above a wiki article or book there is one bar (tabs plus search, `barHtml`); breadcrumb, author and badge belong to the article head (`topHtml`), not to a bar of their own. All wiki articles live under `wiki/<slug>/` (and `en/wiki/`): hand-written pages plus the articles `build-kennisbank.js` generates from the bouw.wiki import (they carry its generated marker; the script name and `shared/assets/kennisbank/` kept the old name). The ten subjects and the place of each article are in `scripts/wiki-structure.js`. Regenerate in this order until a second run writes nothing: `build-kennisbank.js`, `build-boeken.js --offline`, `build-wiki-index.js`, `build-wiki-redirects.js`, `build-academy-tabs.js`. The name "Kennisbank" is gone: `kennisbank/` and `en/kennisbank/` only hold `noindex` redirect stubs written from `data/wiki-redirects.json` (the one place to record a moved or removed article, with the reason; `build-kennisbank.js` skips articles listed there as removed). `deploy/wiki-redirects.conf` has the matching nginx 301s and must be included in the server config once (outside this repo). `kennisbank` is in the `SKIP_DIRS` of the page-scanning scripts; keep the stubs out of `sitemap.xml`. New wiki articles and book pages need a hand-added sitemap line.
- Wiki home tiles and sectors: `TILES` and `SECTOR_TILES` in `scripts/wiki-structure.js` hold the short titles, the drawings (`shared/assets/wiki/tegels/*.svg`, 360×180, line drawing on a grid with amber accent) and the articles linked from each tile; `build-wiki-index.js` writes the markup. The sector pages (points of attention per type of construction, subject `sectoren/*`) are own articles in `content/wiki/` without `sources`; a new sector needs both language files, a `SECTOR_TILES` entry with a drawing, a row in `content/wiki/sectoren.*.md` and two sitemap lines. The wiki search also covers the regulation pages (`source: 'regelgeving'`, with an anchor per Bbl article, from `data/regelgeving/`) and the courses listed in `COURSES`; they are not counted as articles.
- Wiki articles that were merged or rewritten live in this repo, not in the import: `content/wiki/<slug>.nl.md` and `<slug>.en.md` (Markdown with a small front matter; read by `scripts/wiki-content.js`, rendered by `build-kennisbank.js` with the same template). A file with the slug of an imported article replaces it. Old slugs in `merged_from` are no longer built; `build-wiki-redirects.js` derives `/wiki/<old>/` and `/en/wiki/<old>/` redirect stubs (noindex, with an anchor) and the nginx lines from that front matter, and resolves chains so the `/kennisbank/` addresses reach the new article in one hop. Such stubs sit inside `wiki/` and `en/wiki/`; `build-wiki-index.js` skips them. An article can have several authors (`authors:` in the front matter, or `<meta name="wiki-authors">` on a hand-written page): the by-line reads "Door A en B", the article is listed on both author pages and the JSON-LD `author` is an array. "Laatst bijgewerkt" of a content article is `updated` from the front matter. Front matter fields, Markdown conventions, the writing rules for phase-2 text and the generator order are in `content/wiki/README.md`; photos from Wikimedia Commons are in `shared/assets/wiki-fotos/` with their credit in `data/wiki-fotos.json` (the build prints maker and licence and stops when one is missing); `node scripts/wiki-content-new.js <slug> <group> <old-slug>…` scaffolds a new article. An article merged into a hand-written page gets a `/wiki/<old>/` line with kind `samengevoegd` in `data/wiki-redirects.json` instead.
- Content is Dutch-first; commit messages in this repo are English Conventional Commits.
- Learning plan (`/academy/leerplan/`: overview, growth plan, general skills, plan for a firm; NL + EN): text in `content/leerplan.js`, pages by `scripts/build-leerplan.js`, which also writes `functies.<lang>.json` from the job profile data. Run it after `build-functieprofielen.js`. The Word template comes from `scripts/build-leerplan-docx.py`. The growth plan stores input only in the visitor's browser; keep it that way. Two extra routes (building physics, construction and IT) live in `content/functieprofielen-plan.js` and stay marked as a proposal until a firm adopts them. `/academy/index.html` and its English copy are hand-written: change both, including the number of job profiles.
- Building basics (`/academy/leerplan/basis/`): title, text and lesson links come from `basis.blocks` in `content/functieprofielen.js`; drawings, sub-parts, exercises and questions from `content/leerplan-basis.js`, in the same order. The same tiles appear on the learning plan, under the towers on the job profile page and on the Academy front page (between the `basis:start` / `basis:end` comments, filled by `build-leerplan.js`).
- Job profiles: the routes architect, property developer, facility management and manager live in `content/functieprofielen-beroepen.js` (proposal, `draft: true`; adds its own knowledge domains through `addDomain`, always at the end so codes stay stable). The worked-out approach, example and pitfalls of the part roles are in `content/functieprofielen-uitwerking.js`. A new route must be added to `GROUPS` in `scripts/build-functieprofielen.js`.
