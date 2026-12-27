# SNDT v1.2.0.1 (patch)

## Classic look
- `sndt.cc/classic/` serves the same build as `/app/` (`scripts/deploy.sh` copies `site/app/index.html`). A script in the head picks the sheet from the path: the new one (`<style id="cssNew">`, the id is added by `scripts/build.py`) or `<style id="cssClassic" media="not all">`, which is the v1.1 sheet (0927687) plus styles for the parts added since and rules ported from the new sheet (tutorial card, pop-up parts, tooltips). It sets `html.classic` and `window.SNDT_CLASSIC`.
- The choice is kept in `localStorage['sndt:ui']`; `/app/` redirects to `/classic/` when it is `classic` (query and hash kept). Never in embed mode (the game's Map mode); the switch only shows on the website's `/app/` and `/classic/` paths (`UI_WEB`).
- `CLASSIC` in the code turns off the new look's layout helpers: inspector head card, card decoration and morphing, sliding highlights, tooltips, tools in the top bar, the theme circle, vertical custom scrollbars and the brief timeline view. Ribbon from 1779px as in v1.1, Gallery back next to Share, zoom stays on the map on phones, tutorial targets mapped to the v1.1 controls (the selection bar step is skipped).
- Switch: `#uiBtn` (`data-act="ui-switch"`) in the ··· menu, the phone menu (slot `ui`) and the classic top bar; strings in all languages.
- `scripts/build.py`: the head now runs to `<!--/head-->`.

## Fixes
- Timeline track: `fancyScrollX`, a sideways custom scrollbar in the track's bottom padding (the browser's overlay bar covered the cards).
- Phones: the top bar uses `overflow-clip-margin` (the pills' shadows were clipped); the menu and sheet ✕ look like the pop-ups' `.mx`; the Bends button is no longer squeezed by `flex:1` in the menu's zoom row.

## Translations
- Every tutorial chapter name and step in all 11 languages (`i18n/*.json`: 1463 strings).
