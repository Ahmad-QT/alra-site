# Kept for later: the options the site was chosen from

Nothing in this folder is published. GitHub Pages serves `public/` only.

The repository is public, so only `brand/` and this file are committed. The rest of this folder, the comparison-page sources (`tools/draft_themes.py`, `tools/draft_logos.py`, `tools/options.css`, `tools/logos.css`) and `tools/review/` stay on the owner's machine, with a second copy in `~/Documents/Alra_Brand/Site_Options_Dec2026/`.

## What is here

- `brand/<scheme>/`: the logo (the checked A) for each color scheme: the mark for light and dark backgrounds and in one color, a phone icon, browser-tab icons and a share image. Made by `tools/make_brand.js`.
- `preview/`: the whole site in every scheme (blue, green, indigo, live; each following the device, forced light and forced dark), the color comparison page `/colors` and the logo options page `/logos`. Rebuild with `python3 tools/build.py --options`; look at it with `python3 tools/preview.py 8798 design/preview`.
- `launch-pack-dec1/`: the page shown to the owner on 1 Dec 2026: final site, logos, business cards, roadmap.
- `changes-dec1/`: the before-and-after report of the ten reviewers' wording pass.
- `logo-options/`: notes on the eleven logo drawings; the drawings themselves are in `tools/draft_logos.py`.
- Business cards: `tools/brand/business-card/` (print file and its generator). PDFs are in `~/Documents/Alra_Brand/Business_Card_Dec2026/`.

## The choice in force (the owner, 1 Dec 2026)

Midnight blue, the light version, on every device. The logo is the checked A as first drawn.

## To switch the color scheme

1. In `tools/build.py`, set `SCHEME` to `green`, `indigo` or `live`. The values of every scheme are in `tools/themes.py`.
2. `python3 tools/build.py`. The stylesheet takes the new colors, and the icons and share image are copied from `design/brand/<scheme>/`.
3. For cards in that scheme, open the card file with `?scheme=green` (or the others).
4. Check `http://127.0.0.1:8796/` and commit.

The "live" scheme also changes typefaces and corners; those rules are in `tools/options.css` under "option 4" and would need moving into `tools/site.css`.

## To bring back a dark version

The site is light only by the owner's choice. Each scheme's dark values are in `tools/themes.py` (`dark`). Add them to `tools/site.css` under `@media (prefers-color-scheme: dark)` and check every page.

## To change the logo

The ten other drawings are on `/logos` in the preview. The header's logo is in `tools/build.py` (`header`), and the icon drawings are in `tools/make_brand.js`.

## Sentences waiting for approval

`pending-sentences.json` (on the owner's machine only) holds the words of each sentence the owner has not yet approved, keyed to an empty `<mark>` in the page source. To approve one, write its words into that mark and add its id to `APPROVED` in `tools/build.py`.
