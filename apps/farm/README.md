# Viverst Farm — farm.viverst.com

Plain static site: one HTML file per page, no framework, no npm packages.
It is **not** an npm workspace (there is no package.json here on purpose), so
it cannot affect the other apps' installs or builds.

```
apps/farm/
├─ public/            what Vercel serves (generated, committed)
│  ├─ index.html, about/, services/…, training/…, 404.html
│  ├─ sitemap.xml, robots.txt
│  ├─ site.<hash>.css, site.<hash>.js
│  ├─ img/            photos (640 and 1280 px WebP), logo, icons, share image
│  └─ fonts/          Fraunces + Roboto Flex, self-hosted
├─ tools/
│  ├─ generate.py     all page content lives here
│  ├─ site.css        styles (source)
│  ├─ site.js         behaviour (source)
│  └─ check.mjs       pre-deploy check (links, images, titles, placeholders)
└─ vercel.json
```

## Change content

1. Edit `tools/generate.py` (text, services, courses), `tools/site.css` or `tools/site.js`.
2. Rebuild: `python apps/farm/tools/generate.py` (needs Python 3 and `pip install pillow`).
3. Check: `node apps/farm/tools/check.mjs`.
4. Commit `apps/farm` and push. Vercel runs the same check; if it fails, nothing deploys.

## Forms

Forms are checked in the browser, then open the visitor's email app addressed to
farm@viverst.com with every answer filled in and a reference number. A WhatsApp
button sends the same text as a fallback. Nothing is stored on a server.

## Vercel project (one-time)

New project from this repo → Root Directory `apps/farm` → Framework "Other".
Build settings come from `vercel.json`. Then add the domain `farm.viverst.com`.
