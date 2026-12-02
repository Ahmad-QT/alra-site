# alraintelligence.com

Static site for Alra Intelligence LLC, served by GitHub Pages from `public/`.

## Layout

- `tools/pages/*.html`: one file per page. A few header lines (`title:`, `description:`, optional `form: yes`, `script:`), a blank line, then the page's content.
- `tools/site.css`: the stylesheet. `tools/static/`: fonts, images, the two scripts, `robots.txt`.
- `tools/build.py`: wraps each page in the shared head, header, menu and footer, writes the colors of the chosen scheme into the stylesheet, and writes `public/`. No dependencies.
- `tools/preview.py`: a local server that behaves like GitHub Pages (`/services` serves `services.html`).
- `design/`: everything kept for later and never published. See `design/README.md`.

## Change a page

```
python3 tools/build.py
python3 tools/preview.py 8796
```

Edit the file in `tools/pages/`, build, and check http://127.0.0.1:8796/ before committing. Commit both the source and `public/`. When `site.css` or a script changes, bump `V` in `tools/build.py`.

## Sentences waiting for approval

A sentence wrapped in `<mark class="tbc" data-id="...">` is a fact the owner has not confirmed. The published site leaves it out, or prints its `data-else` text. When he says yes, add its id to `APPROVED` in `tools/build.py` and rebuild. The build lists the ids still waiting.

## Rules the pages keep

- No inline styles or scripts: the content security policy in each page's head forbids them.
- The contact form posts to the relay in the `alra-api` repository. **The site and the relay ship together**: the relay must already know the site's `kind: "message"` before the site goes live, or senders get the wrong confirmation.
- Example screens and figures are marked as examples. Nothing on the site is client data.
- The first step is the "Readiness Assessment". No price figure appears on the site.

## Publishing, and why one job runs on GitHub's machines

`.github/workflows/pages.yml` rebuilds `public/`, stops if the committed copy differs, and publishes it. It runs on a GitHub-hosted runner because GitHub Pages can only be published by GitHub's own deployment job. It takes well under a minute. Everything else is proved locally before a push.
