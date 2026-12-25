# OpenAEC Foundation website

The website of the OpenAEC Foundation: https://open-aec.com. The foundation
develops and promotes open source software for the whole construction chain.

## What is in this repository

- The homepage with the catalogue of tools, and a product page per tool.
- The Academy: courses, the wiki, the library, building details and AI skills.
- News per week, the roadmap, statistics and the pages about the foundation.
- Machine-readable copies for AI assistants: `/llms.txt`, `/api/tools.json` and
  the Markdown mirrors under `/md/`.

The site is available in six languages: Dutch, English, French, Turkish,
Spanish and German. The Dutch pages are the source; the other languages are
generated into `/en/`, `/fr/`, `/tr/`, `/es/` and `/de/`. Visitors get English
unless they choose another language.

## How it is built

Static HTML, CSS and JavaScript. There is no build step, no framework and no
`package.json`. Node is only used for the generator scripts in `scripts/`,
which refresh the figures, release notes, downloads, language pages and the
sitemap. Everything they generate is committed.

Run the site locally:

```bash
npx serve
```

Refresh the data that comes from GitHub (needs `GITHUB_TOKEN`):

```bash
node scripts/update-website.js --no-commit
```

The checks are plain Node scripts, for example:

```bash
node scripts/check-open-pile-plan-studio.js
node --test scripts/check-seo-basics.test.js
```

`CLAUDE.md` describes the structure, the generators and the checks in detail.
Analytics setup and maintenance: [docs/analytics.md](docs/analytics.md).

## Publishing

A push to `main` publishes the site: a workflow copies the files to the server
with rsync. A second workflow refreshes the generated data every day.

## Feedback

Feedback links point to https://open-feedback-studio.open-aec.com/. Its source
lives in `OpenAEC-Foundation/open-feedback-studio`. The old address `/feedback/`
redirects there; the server rule is in `deploy/feedback-redirect.conf`.

## Licence

See [LICENSE.md](LICENSE.md).

## Contact

info@open-aec.com
