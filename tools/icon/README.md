# Launcher icon

The app mark is the brand's own: a white speech bubble carrying the **HTG**
monogram above a neon-green keyboard, on deep green. The source is a raster
logo, committed once at `brand/htg-logo-green-1024.png`, and everything else is
derived from it by `gen_brand_icon.py`: the mark is cropped to a centred square
around itself, fitted to the 66dp safe circle so no launcher mask clips it
(circle, squircle, rounded square or teardrop), and feathered into the same
solid green the background layer wears, so the two adaptive layers read as one
canvas.

## Regenerate

```bash
python3 tools/icon/gen_brand_icon.py
```

Needs Pillow with WebP support, nothing else — the logo is the drawing. To
measure without writing, pass `--preview-only`; to work from another logo,
pass `--logo PATH`.

## What it writes

| Output | Purpose |
| --- | --- |
| `drawable/ic_launcher_background.xml` | adaptive background, the brand's own green |
| `mipmap-*/ic_launcher_fg.webp` | adaptive foreground, the feathered mark at every density |
| `mipmap-*/ic_launcher_monochrome.webp` | Android 13+ themed icon, the mark's own silhouette |
| `mipmap-*/ic_launcher{,_round}.webp` | legacy pre-O icons, centre-72dp crop |
| `app/src/main/ic_launcher-playstore.png` | 512px store icon, full bleed |
| `fastlane/.../images/icon.png` | the store icon fastlane ships |
| `fastlane/.../images/{featureGraphic,tvBanner}.png`, `drawable-*/tv_banner.png` | the store banners |
| `.github/media/htg-{logo,icon}.png` | the README mark and the repo icon |
| `docs/public/favicon.png`, `docs/public/og-card.png`, `docs/src/assets/logo.png` | the docs site |
| `docs/public/media-kit/logo/*.png` | the press-kit icon and mark PNGs |

The themed icon is a silhouette of the mark itself — bubble, keyboard and all
— lifted from the logo by luminance, so a raster source keeps a real themed
icon rather than a square blob.

## The upstream drawing, kept

`gen_icon.py` still draws the upstream **WM** lockup — keyboard body with a
speech-bubble pin — from vectors and the monogram font. It is the source the
addon-repository variant and the media-kit SVGs trace:

```bash
python3 tools/icon/gen_icon.py
```

Install `fontTools`, `Pillow`, `rsvg-convert` (librsvg) and `cwebp` (webp)
first. You also need the monogram font. The script looks for it at
`~/Downloads/amazobitaemostrov/AmazOOSTROVv.2.ttf`. If your copy lives
somewhere else, pass `--font PATH`. To look before you write anything, pass
`--preview-only --preview out.png`.

### Addon-repository variant

`gen_addon_icon.py` renders that lockup with a puzzle piece in the pin instead
of the monogram. That is the mark for an addon repository. It imports
`gen_icon.py`, so palette, geometry and safe-zone scale stay in step.

```bash
python3 tools/icon/gen_addon_icon.py --out ../wmkeyboard-addon-repository/icon.png
```

`--size` defaults to 256px, which is what `repo.icon` in the repo format wants.
This script needs no font.

### Media kit SVGs and wordmarks

`gen_media_kit.py` renders the wordmark and lockup files offered at
`/media-kit/` — each an SVG plus a PNG render, set in Inter with the kerning
converted to outlines. The icon and mark PNGs beside them are the brand
pipeline's; after changing the logo, re-run both.

```bash
python3 tools/icon/gen_media_kit.py
```

Needs `uharfbuzz` and Inter at
`~/Library/Fonts/Inter-VariableFont_opsz,wght.ttf`. The page's screenshots and
banners need nothing: they are read from `play/` at build time.

## Notes

- The HTG monogram is the brand's own artwork; no font is involved.
- The mark is measured out of the logo, not pinned by hand: change the logo
  and the crop, the safe-zone fit, the green and the themed silhouette all
  follow it.
- The monogram of the upstream drawing is **Amaz Obitaem Ostrov V.2**
  (straight), converted to outlines. The font file is never committed or
  shipped. Only the resulting path data is.
- To restyle the upstream drawing, edit the palette and geometry constants at
  the top of `gen_icon.py`, then re-run it.
