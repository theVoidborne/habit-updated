# HABIT website v4 — local copy of habitdaily.in

A separate working version of the live Shopify site (theme "HABIT Refresh – Mobile Product
and Recipes", t/25), copied on 3 Dec 2026. The GitHub MVP (`../HABIT Website Site`,
theVoidborne/habit-website) is untouched.

Run it: preview `habit-v4` in the Claude app, or `python3 tools/serve.py` → http://localhost:8830

## Folders
| Path | What |
|---|---|
| `src/pages/<page>/layout.html` | page shell; `<!-- @section x -->` and `<!-- @shared x -->` mark where sections go |
| `src/pages/<page>/<section>.html` | one file per Shopify section (same markup and classes as the agency's Liquid) |
| `src/shared/` | announcement bar and footer sections used on every page |
| `src/assets/` | put edited CSS/JS/images here under the same path as in `site-live/` (e.g. `cdn/shop/t/25/assets/habit-storefront.css`); they override the live copies |
| `site-live/` | untouched snapshot of the live site (pages, CSS, JS, images, videos, product data) |
| `site/` | built output that the server serves (do not edit; rebuild) |
| `theme/` | the agency's newer theme zip (blog-and-product-tiles), for reference |
| `tools/` | `build.py` (src → site), `serve.py` (server + fake cart), `check.py` (missing files), `mirror.py` + `split.py` (re-copy live, only needed again for a fresh snapshot) |

## Edit loop
1. Edit a section in `src/pages/...` or `src/shared/...`, or a CSS/JS file in `src/assets/...`.
2. `python3 tools/build.py`, then reload the browser.

## Notes
- Cart, quantity, cart drawer, search suggestions and "people also bought" work against a
  fake in-memory cart (resets when the server restarts). Checkout, login and forms are off.
- Shopify analytics, pixels, Google tags and Razorpay are stripped. Judge.me reviews and
  Google Fonts still load from the web, as on live.
- Section file names map to `theme/sections/habit-*.liquid`, so moving changes back into the
  Shopify theme is section by section.

## Viewing it on GitHub
`docs/` is the version GitHub Pages shows at https://thevoidborne.github.io/habit-updated/
(repo Settings, Pages, Deploy from a branch, `main`, `docs`). The cart runs in the visitor's
browser; checkout and forms are off. To refresh it after an edit, run `tools/build.py`, then
`tools/pages.py`, then `tools/push.sh`.
