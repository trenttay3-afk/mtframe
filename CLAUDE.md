# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

MT Frame Studio — a hand-built static marketing site for a wedding & portrait photography studio (`mtframestudio.com`). No framework, no bundler, no package.json. Plain HTML + CSS + vanilla JS, plus two Python scripts that regenerate the images and gallery pages from source material.

## Running locally

The repo root **is** the site root (the README's `cd website` is stale — there's no `website/` subdir):

```bash
python build.py            # regenerate top-level HTML + sync gallery chrome
python3 serve.py           # http://127.0.0.1:8765 (resolves clean URLs like GitHub Pages)
```

There is no test suite and no linter. `build.py` is idempotent — safe to run anytime.

## Regenerating images and galleries

Both scripts contain **hard-coded absolute paths** near the top that point to a specific sandbox (`/sessions/beautiful-jolly-darwin/mnt/MTFrameStudio Website/...`). They will not run on another machine without editing `SRC` / `ROOT` to point at the local originals folder.

```bash
python3 build_images.py      # slices originals → assets/images/<cat>/NN.jpg + NN-thumb.jpg, writes manifest.json
python3 build_galleries.py   # emits galleries/{weddings,portraits,maternity,events}.html
```

`build_images.py` depends on Pillow (`pip install Pillow`).

## Architecture

- **Top-level pages are built from `_src/` + `_partials/`**: sources live in `_src/index.html`, `_src/about.html`, `_src/investment.html`, `_src/contact.html`, `_src/404.html` with `{{NAV}}` / `{{FOOTER}}` placeholders. `build.py` injects the shared partials and writes the final HTML to repo root (where Pages serves it). Edit sources, never the generated top-level files — they get overwritten.
- **Gallery pages are hand-edited with chrome synced in**: `galleries/*.html` carry their own body/meta/JSON-LD but their `<nav>` and `<footer>` blocks get surgically replaced by `build.py`'s `sync_gallery_chrome()` so nav changes propagate. Full regeneration from `build_galleries.py`'s `CATS` spec is still available but opt-in (see note below).
- **Nav/footer live in `_partials/nav.html` and `_partials/footer.html`**: placeholders are `{{BASE}}` (path to site root), `{{GALLERIES}}` (path to galleries dir), and `{{ACTIVE_home|about|weddings|…}}`. Change navigation here once.
- **Image set is generated**: files under `assets/images/<category>/NN.jpg` and `NN-thumb.jpg` come from `build_images.py`'s `PLAN` list. Category folders and filenames mirror that list — keep them in sync. Image dimensions are written to `assets/images/manifest.json`.
- **Gallery CATS is out of sync with disk**: `build_galleries.py`'s `CATS` dict currently lists more images than exist on disk (weddings/maternity/events). Running `build_galleries.py` will emit gallery HTML referencing missing images and will also drop the hand-edited `<meta>` and JSON-LD blocks that are currently on the gallery pages. Trim `CATS` and fold the extra meta into the template before running it.
- **Web images (WebP)**: `build.py` writes `assets/images/<cat>/thumbs/NN.webp` (1200px, grid) and `assets/images/<cat>/web/NN.webp` (2400px, lightbox) from the original `NN.jpg` masters, plus `web/hero.webp`. Pages and CSS reference the `.webp` files; originals stay as masters (and in sitemap/JSON-LD). Hero files in `assets/images/hero/` have `.webp` twins.
- **Gallery lead**: `GALLERY_LEAD` in `build.py` picks two images per gallery (main + side, shown at matched heights; the third tuple field is unused), rendered via `{{GALLERY_LEAD}}` above the masonry grid; those two are removed from the grid.
- **Home**: editorial `.spread` section (full-bleed + offset pair + wide image) and a CSS-only hero crossfade (`.hero__slide`). Phones get a floating `.book-fab` Inquire button (in the footer partial; toggled in `main.js`).
- **JS is a single vanilla IIFE**: `assets/js/main.js` (nav toggle, reveal-on-scroll, lightbox keyboard nav ←/→/Esc, contact form → Formspree with client-side validation; nothing is stored in the browser).
- **Legal pages**: `_src/privacy.html`, `_src/terms.html`, `_src/refunds.html` (linked from the footer partial). The privacy policy lists every third-party service the site loads; update it whenever one is added or removed (analytics, embeds, fonts, form backend). The site sets no cookies, so there is no consent banner; adding any tracker changes that.
- **Accessibility**: every page has a skip link (nav partial) targeting `<main id="main">`; keep new pages wrapped in it. `galleries/index.html` is hand-maintained, so mirror nav/footer partial changes there.
- **Clean URLs**: every internal link, canonical, og:url, JSON-LD URL and sitemap entry uses extensionless, root-absolute paths (`/`, `/about`, `/galleries/`, `/galleries/weddings`). Files stay `about.html` etc.; GitHub Pages serves them at the clean path. Never link to `index.html` or add `.html` to a new link. Use `serve.py` locally, since plain `http.server` can't resolve them.
- **Review short link**: `review.html` (served at `/review`, linked from the footer) is a standalone noindex redirect to the Google review form. It is not built from `_src` and is kept out of `sitemap.xml`; its target URL appears three times in the file.
- **SEO**: per-page JSON-LD blocks (`LocalBusiness`, `WebSite`, `AboutPage`, `ContactPage`, `Service`, `ImageGallery`), plus `sitemap.xml` with `<image:image>` entries. When adding/removing gallery photos, regenerate gallery pages **and** hand-update `sitemap.xml`.
- **Deployment hint**: `.nojekyll` at the root — intended for GitHub Pages.

## External dependencies embedded in source

- **Behold.so Instagram widget** — feed ID `X5gVMeMYahrG5l8urKt4` in `index.html`, styled via CSS custom properties at the bottom of `assets/css/styles.css`. Changing the IG account = change the Behold feed, not the code.
- **Google Fonts** — Bodoni Moda + Cormorant Garamond + Jost, loaded per page (same link in every `_src` head and `galleries/index.html`).

## Brand tokens

Umber `#1e1915` (ground), Ivory `#f5f0e8`, Champagne `#c9ab78` (gold; `#7d6235` for gold text on light grounds). Display/headlines: Noto Serif Display, condensed (font-stretch 72%) and Light, self-hosted as "MT Display" from `assets/fonts/noto-serif-display-latin-wdth-normal.woff2`. Cormorant Garamond italic (accents, slogan) + Jost (body, UI). Bodoni Moda appears only in the gold MT of the slogan (`--mt`). Slogan: "Filling the <span class="mt-mark">MT</span> Frames.". Logo: type-led wordmark (`assets/images/logo/wordmark-nav.svg` one line, `wordmark-reverse.svg` with STUDIO) and the staggered MT monogram (`monogram.svg`, favicons, `mark.png`). No arch or icon. Full brand guidelines live in the MT Frame Studio design system.
