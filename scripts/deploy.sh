#!/usr/bin/env bash
# Builds the website (landing page from src/landing.html, editor from src/sndt.html into /app/ and /classic/, handbook, changelog; pages share
# site/site.css and site/site.js) and deploys it to production (sndt.cc). Run it from the main folder: releases/ (the changelogs) is gitignored.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build.py src/sndt.html site/app/index.html
# the classic look: the same editor at /classic/ (it picks its sheet from the address; see src/sndt.html)
mkdir -p site/classic && cp site/app/index.html site/classic/index.html
python3 scripts/sitechrome.py   # shared top bar, footer and head lines of the website pages
cp src/landing.html site/index.html && mkdir -p site/img && cp src/landing-img/* site/img/
mkdir -p site/handbook && cp src/handbook.html site/handbook/index.html
python3 scripts/changelog.py site/changelog/index.html
cd site
npx --yes vercel@latest deploy --prod --yes --scope vvpaulvvs-projects
