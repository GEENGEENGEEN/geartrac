# GearTRAC brand kit

Direction **A, Refined Gear-G**, chosen 2026-11-28. The overview is in `brand-sheet.png`; the concepts that weren't chosen are in `concepts/`.

## The mark

A gear whose ring opens into a "G". It has 8 teeth, a solid ring and a horizontal bar. "TRAC" is no longer drawn inside the mark; it lives only in the wordmark.

| File | Use |
|---|---|
| `logo-mark.svg` | Default: gold mark, on any background |
| `logo-mark-mono-black.svg` / `logo-mark-mono-white.svg` | One-color printing, stamps, stickers, photos |
| `logo-horizontal.svg` / `logo-horizontal-dark.svg` | Mark + wordmark, for light / dark backgrounds |
| `logo-horizontal-mono-black.svg` / `-mono-white.svg` | One-color lockups |
| `logo-stacked.svg` / `logo-stacked-dark.svg` | Centered layouts: landing page, posters, slip print header |
| `wordmark.svg` | "GearTRAC" alone (Inter Bold, outlined, tracking −1.5%) |
| `app-icon.svg` / `app-icon-maskable.svg` | Sources for the PNG app icons |

In the web app the mark is `src/components/BrandMark.vue`: an inline SVG, with no extra download. Example: `<BrandMark :size="32" />`. Pass `label="GearTRAC"` when the mark stands alone as a link.

## Colors

| Name | Hex | Use |
|---|---|---|
| Gold | `#E3A72F` | The mark; primary buttons; app-icon background |
| Gold ink | `#8A5A00` | Gold as **text** on light backgrounds (Gold itself is too light for text: 2.1:1 on white) |
| Ink | `#1C1C1E` | Wordmark on light; mark on the gold app icon |
| Paper | `#F5F5F7` | Wordmark on dark |

## Rules

- **Clear space:** keep empty space around the mark equal to the height of one gear tooth (≈ 1/8 of the mark's height) on all sides.
- **Minimum size:** mark 16 px (favicon) / 8 mm in print; horizontal lockup 96 px wide / 25 mm.
- **Don't:**
  - recolor the mark (other than gold, black or white), or put gold on gold;
  - stretch it, rotate it, or add outlines, shadows or gradients;
  - put "TRAC" back inside the gear, or set the wordmark in another font;
  - place the gold mark on busy photos (use the white version on a dark overlay).

## Web icons (in `geartrac_frontend/public/`)

| File | Size | Purpose |
|---|---|---|
| `favicon.svg` | vector | Browser tab (modern browsers) |
| `favicon.ico` | 16, 32, 48 | Browser tab (older browsers, Windows) |
| `apple-touch-icon.png` | 180 | iPhone / iPad home screen |
| `icon-192.png`, `icon-512.png` | 192, 512 | Android / installed app |
| `icon-maskable-512.png` | 512 | Android adaptive icon (mark inside the safe zone) |
| `og-image.png` | 1200 × 630 | Link previews (Messenger, Facebook, Slack) |
| `site.webmanifest` | — | App name, colors and icons for "Add to Home Screen" |

`og:image` is a relative path. Once GearTRAC has a public address, change it in `index.html` to the full URL (e.g. `https://geartrac.example/og-image.png`), because some sites only accept absolute links.

## Regenerating

The marks were drawn as code (exact geometry), so they can be regenerated at any size. Ask Claude to "regenerate the GearTRAC brand kit". The geometry is: ring r = 21 and counter r = 10.5 in a 64-unit box; teeth at 22.5° + n·45°; the opening cut from −50° to −3°; the bar at x 33–53.2, y 28.2–35.8; corners softened by 0.7.
