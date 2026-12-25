/*
 * Draws the picture that Facebook, LinkedIn, Discord and the rest show under a shared link, and the banner of a
 * repository on GitHub, in one look for every project: the project itself fills the picture, and one band runs along
 * the bottom with the logo and the name on the left and the address, always ending in dawidolko.pl, on the right.
 *
 *   PLAYWRIGHT=/path/to/playwright-core/index.mjs CHROME=/path/to/chrome-headless-shell node standard/share/share.mjs jobs.json [word ...]
 *
 * With words it draws only the jobs whose `out` contains one of them. `jobs.json` beside this file holds the pictures
 * of every project; its paths start in the folder that holds all checkouts, so it is run from there.
 *
 * A job: { out, title, logo, address, url | image, repo, position, ground, columns, width, wait, scheme, locale, steps, scroll, hide, css }.
 * - `url` is photographed as a visitor sees it, without the floating buttons and notices. `steps` lead to the state
 *   worth showing: a selector or "x,y" is clicked, "key:Enter" is pressed. `scroll` (a selector) moves a part of the
 *   page to the top, `hide` (a selector) and `css` take away what does not belong.
 * - `image` is a file that fills the picture; `position` says which part of it is kept ("top", "center", "50% 20%").
 *   A list of files stands whole, side by side, on `ground`; with `columns` the files fill a grid instead.
 * - `repo: true` draws 1280x640, the size GitHub asks for, instead of 1200x630.
 * - `out` ends in .jpg or .png; its folder is made when it is missing. A list of files gets the same picture.
 * - `site` instead of `url` draws one picture for every page: the script reads sitemap.xml, and each page is
 *   photographed into the folder `out` under the path its og:image names. `pages` gives single paths fields of their own.
 */
import { mkdirSync, readFileSync } from "node:fs";
import { dirname, extname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = (file) => fileURLToPath(new URL(file, import.meta.url));
const { chromium } = await import(pathToFileURL(process.env.PLAYWRIGHT).href);
const TYPES = { ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp" };
const data = (path, type = TYPES[extname(path).toLowerCase()]) => `data:${type};base64,${readFileSync(path).toString("base64")}`;
const text = (value) => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;");
const FLOATING = ".supb,.a11yp-toggle,[class*=a11yp-]:not(html):not(body),.support-button,[class*=cookie i],[id*=cookie i],[class*=consent i]{display:none!important}";
const BAND = 100;
const fonts = ["latin", "latin-ext"]
  .map((set) => `@font-face{font-family:Band;font-weight:300 800;src:url(${data(here(`opensans-${set}.woff2`), "font/woff2")});${set === "latin" ? "" : "unicode-range:U+0100-02BA,U+1E00-1E9F;"}}`)
  .join("");

const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });

async function pagesOf({ site, out, pages = {}, ...job }) {
  const read = async (url) => (await fetch(url)).text();
  const places = (xml) => [...xml.matchAll(/<loc>\s*([^<\s]+)/g)].map((match) => match[1]);
  const found = new Map();
  for (const entry of places(await read(new URL("/sitemap.xml", site)))) {
    for (const url of entry.endsWith(".xml") ? places(await read(entry)) : [entry]) {
      const tag = /<meta[^>]*property="og:image"[^>]*>/.exec(await read(url))?.[0] ?? "";
      const picture = /content="([^"]+)"/.exec(tag)?.[1];
      if (picture && !found.has(picture)) found.set(picture, url);
    }
  }
  return [...found].map(([picture, url]) => ({ ...job, url, ...pages[new URL(url).pathname], out: join(out, new URL(picture).pathname) }));
}

async function photograph(job, ratio) {
  const width = job.width ?? 1280;
  const context = await browser.newContext({
    viewport: { width, height: Math.round(width / ratio) },
    deviceScaleFactor: 1.5,
    colorScheme: job.scheme ?? "light",
    locale: job.locale ?? "en-GB",
    bypassCSP: true,
    serviceWorkers: "block"
  });
  const page = await context.newPage();
  await page.goto(job.url, { waitUntil: "load", timeout: 45000 });
  await page.addStyleTag({ content: FLOATING + (job.hide ? `${job.hide}{display:none!important}` : "") + (job.css ?? "") });
  for (const step of job.steps ?? []) {
    const point = /^(\d+),(\d+)$/.exec(step);
    if (step.startsWith("key:")) await page.keyboard.press(step.slice(4));
    else if (point) await page.mouse.click(Number(point[1]), Number(point[2]));
    else await page.locator(step).first().click({ timeout: 8000 });
    await page.waitForTimeout(1500);
  }
  if (job.scroll) await page.locator(job.scroll).first().evaluate((part) => part.scrollIntoView({ block: "start", behavior: "instant" }));
  await page.waitForTimeout(job.wait ?? 2500);
  const shot = await page.screenshot({ type: "png" });
  await context.close();
  return `data:image/png;base64,${shot.toString("base64")}`;
}

async function draw(job) {
  const [width, height] = job.repo ? [1280, 640] : [1200, 630];
  const list = Array.isArray(job.image);
  const pictures = job.image ? [job.image].flat().map((file) => data(resolve(file))) : [await photograph(job, width / (height - BAND))];
  const [, own = "", home] = /^(.*?)(dawidolko\.pl)$/.exec(job.address ?? "dawidolko.pl") ?? ["", "", job.address];
  const page = await browser.newPage({ viewport: { width, height } });
  await page.setContent(`<!doctype html><meta charset="utf-8"><style>${fonts}
*{box-sizing:border-box;margin:0}body{width:${width}px;height:${height}px;overflow:hidden;font-family:Band,sans-serif;background:#0e0d10}
.p{height:${height - BAND}px;${list ? `background:${job.ground ?? "#1a181d"}` : `background:url(${pictures[0]}) ${job.position ?? "center top"}/cover no-repeat`}}
.p.row{display:flex;justify-content:center;align-items:center;gap:36px}.p.row img{border-radius:14px}
.p.grid{display:grid;grid-template-columns:repeat(${job.columns ?? 1},1fr);grid-auto-rows:1fr;gap:10px}.p.grid img{width:100%;height:100%;min-height:0;object-fit:cover;object-position:top}
.b{height:${BAND}px;display:flex;align-items:center;gap:20px;padding:0 40px;color:#f4f1f7;white-space:nowrap}
.l{width:60px;height:60px;object-fit:contain;border-radius:12px;flex:none}
h1{font-size:${job.title.length > 34 ? 25 : job.title.length > 24 ? 29 : 34}px;font-weight:800;letter-spacing:-.01em}
.a{margin-left:auto;display:flex;align-items:center;font-size:27px;font-weight:700}.a i{font-style:normal;font-weight:400;color:#c0b9c9}
.a img{width:52px;height:52px;border-radius:50%;margin-right:16px}</style>
<div class="p ${!list ? "" : job.columns ? "grid" : "row"}">${list ? pictures.map((picture) => `<img src="${picture}">`).join("") : ""}</div><div class="b">${job.logo ? `<img class="l" src="${data(resolve(job.logo))}">` : ""}<h1>${text(job.title)}</h1><div class="a"><img src="${data(here("mark.png"))}"><span><i>${text(own)}</i>${text(home)}</span></div></div>`);
  await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map((image) => image.decode())]));
  await page.evaluate(([room, tall]) => {
    const images = [...document.querySelectorAll(".row img")];
    const ratios = images.map((image) => image.naturalWidth / image.naturalHeight);
    const free = room - 36 * (images.length - 1);
    const size = Math.min(tall, free / ratios.reduce((sum, ratio) => sum + ratio, 0));
    images.forEach((image, index) => Object.assign(image.style, { height: `${size}px`, width: `${size * ratios[index]}px` }));
  }, [width - 80, height - BAND - 60]);
  for (const file of [job.out].flat()) {
    const out = resolve(file);
    mkdirSync(dirname(out), { recursive: true });
    await page.screenshot({ path: out, ...(out.endsWith(".png") ? { type: "png" } : { type: "jpeg", quality: 88 }) });
  }
  await page.close();
}

let failed = 0;
const [list, ...words] = process.argv.slice(2);
const wanted = JSON.parse(readFileSync(list, "utf8")).filter((job) => !words.length || words.some((word) => String(job.out).includes(word)));
const jobs = (await Promise.all(wanted.map((job) => (job.site ? pagesOf(job) : [job])))).flat();
for (const job of jobs) {
  try {
    await draw(job);
  } catch (error) {
    failed += 1;
    console.error(`${job.out}: ${String(error.message).split("\n")[0]}`);
  }
}
await browser.close();
process.exitCode = failed ? 1 : 0;
