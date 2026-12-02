// Makes the logo files, browser-tab icons, phone icons and share images for each color scheme.
// Run:  PLAYWRIGHT=/path/to/node_modules/playwright node tools/make_brand.js      (needs Playwright)
// Files go to design/brand/<scheme>/. tools/build.py copies the site's own scheme's icons into public/.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', 'design');
const themes = require('./brand_themes.json');
const DEFAULT = 'blue';
const A = 'M10.5 56 L32 8.5 L53.5 56', C = 'M25 39 L31 46 L51 18.5';           // the logo as chosen
const As = 'M9.5 57 L32 8 L54.5 57', Cs = 'M24.5 38.5 L31 46.5 L52 17';       // sturdier drawing for small sizes
const mark = (a, c, sw, id) => `<defs><mask id="${id}" maskUnits="userSpaceOnUse" x="-8" y="-8" width="80" height="80"><rect x="-8" y="-8" width="80" height="80" fill="#fff"/><path d="${id === 's' ? Cs : C}" fill="none" stroke="#000" stroke-width="${sw[1]}" stroke-linejoin="miter"/></mask></defs>` +
  `<path d="${id === 's' ? As : A}" fill="none" stroke="${a}" stroke-width="${sw[0]}" stroke-linejoin="miter" stroke-miterlimit="8" mask="url(#${id})"/><path d="${id === 's' ? Cs : C}" fill="none" stroke="${c}" stroke-width="${sw[2]}" stroke-linejoin="miter"/>`;
const svgMark = (a, c) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -5 72 72" width="512" height="512">${mark(a, c, [8, 12, 6.4], 'm')}</svg>\n`;
const tile = (bg, a, c, scale, radius) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="512" height="512"><rect width="64" height="64" rx="${radius}" fill="${bg}"/><g transform="translate(${32 - 32 * scale} ${32 - 32 * scale + 0.6}) scale(${scale})">${mark(a, c, [10, 15, 8.5], 's')}</g></svg>\n`;
const og = (t, name) => `<!doctype html><meta charset="utf-8"><style>
*{margin:0;box-sizing:border-box} body{width:1200px;height:630px;background:${t.deep};color:${t['deep-ink']};font-family:"Inter",Arial,sans-serif;padding:64px 72px;display:flex;flex-direction:column;justify-content:space-between;
 background-image:radial-gradient(900px 520px at 100% 0%, ${t['deep-surface']}, transparent 70%)}
.top{display:flex;align-items:center;gap:18px;font:600 34px/1 "Source Serif 4","Source Serif 4 Display",Georgia,serif} .top svg{width:58px;height:58px}
h1{font:600 84px/1.06 "Source Serif 4 Display","Source Serif 4",Georgia,serif;letter-spacing:-.012em;max-width:980px} h1 em{font-style:normal;color:${t['deep-accent']}}
.bot{display:flex;justify-content:space-between;align-items:flex-end;font-size:26px;color:${t['deep-soft']}} .lab{font:600 22px/1 "Inter",Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:${t['deep-accent']}}
</style><div class="top">${svgMark(t['deep-ink'], t['deep-accent']).replace('width="512" height="512"', '')}Alra Intelligence</div>
<h1>See where the work stands, <em>and why a number is off.</em></h1>
<div class="bot"><span class="lab">Assess. Build. Run.</span><span>alraintelligence.com</span></div>`;
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ deviceScaleFactor: 1 }); const p = await ctx.newPage();
  const shotSvg = async (svg, size, file, transparent) => {
    await p.setViewportSize({ width: size, height: size });
    await p.setContent(`<style>*{margin:0}html,body{background:transparent}svg{display:block;width:${size}px;height:${size}px}</style>${svg}`);
    await p.screenshot({ path: file, omitBackground: !!transparent });
  };
  for (const [key, th] of Object.entries(themes)) {
    const t = th.light, dir = path.join(ROOT, 'brand', key); fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, 'logo-mark.svg'), svgMark(t.ink, t.accent));
    fs.writeFileSync(path.join(dir, 'logo-mark-reversed.svg'), svgMark(t['deep-ink'], t['deep-accent']));
    fs.writeFileSync(path.join(dir, 'logo-mark-one-color.svg'), svgMark(t.deep, t.deep));
    fs.writeFileSync(path.join(dir, 'icon.svg'), tile(t.deep, t['deep-ink'], t['deep-accent'], 0.66, 0));
    await shotSvg(svgMark(t.ink, t.accent), 512, path.join(dir, 'logo-mark-512.png'), true);
    await shotSvg(svgMark(t['deep-ink'], t['deep-accent']), 512, path.join(dir, 'logo-mark-reversed-512.png'), true);
    for (const [size, file, scale, radius] of [[512, 'icon-512.png', 0.66, 0], [192, 'icon-192.png', 0.66, 0], [180, 'apple-touch-icon.png', 0.66, 0], [48, 'favicon-48.png', 0.78, 9], [32, 'favicon-32.png', 0.8, 9], [16, 'favicon-16.png', 0.84, 9]])
      await shotSvg(tile(t.deep, t['deep-ink'], t['deep-accent'], scale, radius), size, path.join(dir, file), radius > 0);
    await p.setViewportSize({ width: 1200, height: 630 }); await p.setContent(og(t, th.name)); await p.waitForTimeout(250);
    await p.screenshot({ path: path.join(dir, 'og-image.png') });
    console.log('made', key);
  }
  await b.close();
})();
