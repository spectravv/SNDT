# SNDT v1.2 — The “New Year New Me” Update

## Editor redesign (`src/sndt.html`)
- Floating UI: the header is split into `.fp` pills (logo, map, tools, search/undo/redo/account/⋯ menu `#moreDd`, mode switches, Map/Timeline/Export) over a full-bleed map; `#left` (Lines, Stations) and `#right` (map settings) are floating cards. CSS block "floating UI (2026-12)", JS after "floating UI helpers (2026-12)".
- Cards: `paneDeco()` wraps pane bodies in `.pb>.pi>.pc` (height animates via `grid-template-rows`) and adds header icons and value previews; `applyFolds` sets `.closed` before reading layout, so closed cards no longer replay their fold on every redraw.
- Selection: header card `.ihead`; `morphInsp()` patches the DOM when the same object stays selected instead of rebuilding it; floating action bar `#sheetActs` (Duplicate, Select several, Remove from lines, Delete, Done).
- Sliding highlight ("lens", clip-path) on segmented controls, `.opts` highlight glides (WAAPI), custom tooltip `.xtip` on hover devices, number steppers `.nstep` on number fields, custom scrollbars `fancyScroll()`.
- Popups: header bar with icon, ✕ corner, staggered rows. The blur behind them is `filter: blur(3px)` on `.app` while a `.scrim` is open: a `backdrop-filter` made every frame about 5× slower in Firefox while a popup was open.
- Animated Map ⇄ Timeline switch, timeline card drag with FLIP (touch: hold 320 ms), brief ⇄ detailed view morph; `modeAnim()` grows and folds Advanced-only panes.
- Phone: three top pills, bottom tool dock, Map settings and Lists buttons, bottom sheets.
- Theme: light and dark only (default light; the old "auto" counts as light), floating `#themeFab`, circular View Transition reveal (`themeSwap`, cross-fade fallback). Dark chrome outline and shadow `#d8d6d0` (`--edge`, `--sh`, `--hard`).
- Toasts sit under the top bar.
- Tutorial: `TUT` rewritten as 7 chapters (basics, tracks, stations, look, timeline, share, settings) with a persistent spotlight and card (`tourShow`). New chapter strings are English only for now.
- What's new 1.2: 6 items in all 11 languages.

## Map
- Water: Land mode (`land:true` fills) and Water everywhere (`settings.sea`: `bgPaint()` is the water colour, the mask holds the land).
- London: step-free stations drawn as the blue wheelchair disc (`sfMark`), tighter interchange rings. A Hong Kong style set exists but is hidden (`SETS_OFF`).
- Station code order: reorder an interchange's codes from the station panel.
- Pills taller than wide turn on their side (`markGeom`).

## Faster (measured with a Firefox profiler run)
- The dot grid is a CSS gradient on `#gridC` (`gridCss()`), not an SVG pattern of about 20 000 circles that Firefox drew again on the CPU at every zoom step.
- `waterSVG()` paints the shapes directly, without a mask, when nothing cuts the water out and the colour is solid (pixel-identical).
- Zooming: CPU drawing 761 → 301 ms per 50 steps; panning: 101 → 0 ms.
- `render()` only writes `aria-pressed` when it changes (each write woke the lens observer, which measured layout).

## Accounts
- Email sign-in with a one-time code instead of a magic link.

## Website
- Shared `site/site.css` and `site/site.js`: theme shared with the editor (`sndt:theme`), phone menu, scroll-in, folding sections, a parallax background of transit lines in the margins. `scripts/sitechrome.py` writes the head, top bar and footer into every page (footer version from `releases/`); `scripts/deploy.sh` runs it.
- Rebuilt pages: home (`src/landing.html`), handbook (`src/handbook.html`: live demos, one reading line for both contents rails), changelog (`scripts/changelog.py`), privacy, terms, trains.

## Desktop app
- Platform layer: a Save dialog for downloads, links open in the system browser.

## Fixes
- MTR route type checkboxes: two listeners were in the wrong function and threw `m is not defined`.
- Timeline: dragging a card froze in Chrome (the browser's own text drag took over).
- sndt.cc/changelog was empty after the 2026-12-16 deploy (built without `releases/`); `changelog.py` now stops with an error instead of writing an empty page.
