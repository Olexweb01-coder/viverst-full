/* Viverst Farm: pre-deploy check. Runs on every Vercel build (see vercel.json),
   so a broken link, a missing image or a leftover placeholder stops the deploy
   and the live site stays as it was. Run it locally with:
     node apps/farm/tools/check.mjs */
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const pub = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../public')
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)])
const files = walk(pub)
const pages = files.filter((f) => f.endsWith('.html'))
const problems = []
const bad = (f, msg) => problems.push(`${path.relative(pub, f)}: ${msg}`)

const exists = (url) => {
  const p = decodeURIComponent(url.split(/[?#]/)[0])
  const f = path.join(pub, p)
  return p.endsWith('/') ? fs.existsSync(path.join(f, 'index.html')) : fs.existsSync(f)
}

for (const f of pages) {
  const h = fs.readFileSync(f, 'utf8')
  const ids = new Set([...h.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]))
  if ((h.match(/<h1[\s>]/g) || []).length !== 1) bad(f, 'needs exactly one <h1>')
  if (!/<title>[^<]{10,}<\/title>/.test(h)) bad(f, 'missing <title>')
  if (!/<meta name="description" content="[^"]{20,}">/.test(h)) bad(f, 'missing meta description')
  if (!/rel="canonical"|name="robots" content="noindex"/.test(h)) bad(f, 'missing canonical')
  for (const t of ['{EMAIL}', '{ARROW}', '__EMAIL__', 'Preview only', 'fonts.googleapis.com', 'undefined', 'NaN'])
    if (h.includes(t)) bad(f, `contains "${t}"`)
  for (const [, attr, url] of h.matchAll(/\s(href|src)="([^"]+)"/g)) {
    if (url.startsWith('#')) { if (url.length > 1 && !ids.has(url.slice(1))) bad(f, `in-page link ${url} has no target`); continue }
    if (/^(https?:|mailto:|tel:)/.test(url)) continue
    if (!url.startsWith('/')) { bad(f, `relative ${attr} "${url}" (use a path starting with /)`); continue }
    if (!exists(url)) bad(f, `${attr} "${url}" points to nothing`)
  }
  for (const [, set] of h.matchAll(/srcset="([^"]+)"/g))
    for (const part of set.split(',')) { const u = part.trim().split(/\s+/)[0]; if (!exists(u)) bad(f, `srcset "${u}" points to nothing`) }
  for (const [, j] of h.matchAll(/data-jump="([^"]+)"/g)) if (!ids.has(j)) bad(f, `data-jump "${j}" has no target`)
}

const sm = fs.readFileSync(path.join(pub, 'sitemap.xml'), 'utf8')
for (const [, u] of sm.matchAll(/<loc>https:\/\/farm\.viverst\.com([^<]+)<\/loc>/g)) if (!exists(u)) problems.push(`sitemap.xml: ${u} points to nothing`)
for (const need of ['index.html', '404.html', 'robots.txt', 'sitemap.xml']) if (!fs.existsSync(path.join(pub, need))) problems.push(`missing ${need}`)

if (problems.length) {
  console.error(`Viverst Farm check FAILED (${problems.length}):\n  ` + problems.join('\n  '))
  process.exit(1)
}
console.log(`Viverst Farm check passed: ${pages.length} pages, ${files.length} files, every link and image resolves.`)
