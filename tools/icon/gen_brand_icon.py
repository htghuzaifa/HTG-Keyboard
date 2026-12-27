#!/usr/bin/env python3
"""Regenerate every HTG brand icon from the committed green logo.

The mark is the brand's own: a white speech bubble carrying the HTG monogram
above a neon-green keyboard, on deep green. The source is a raster logo, not a
drawing, so it is committed once at ``brand/htg-logo-green-1024.png`` and
everything else is derived from it:

  drawable/ic_launcher_background.xml       adaptive background, solid green
  mipmap-*/ic_launcher_fg.webp              adaptive foreground, every density
  mipmap-*/ic_launcher_monochrome.webp      themed icon, every density
  mipmap-*/ic_launcher{,_round}.webp        legacy pre-O icons, centre-72dp
  app/src/main/ic_launcher-playstore.png    512px store listing icon
  .github/media/htg-{logo,icon}.png         the README mark and the repo icon
  docs/public/favicon.png                   the docs site favicon
  docs/public/og-card.png                   the social card
  fastlane .../images/icon.png              the store icon fastlane ships
  fastlane .../images/{featureGraphic,tvBanner}.png
  res/drawable-*/tv_banner.png              the leanback banner
  docs/public/media-kit/logo/*.png          the press-kit icon and mark PNGs

Geometry: the artwork (bubble and keyboard) sits centred in the logo with wide
margins, so the logo is cropped to a centred square around the mark and that
crop is fitted to the 66dp adaptive safe circle — the mark never meets a
launcher mask edge, on any shape. The crop's own border is feathered into the
same solid green as the background layer, so the two layers read as one canvas
and the monochrome silhouette stays a silhouette.

Requires: Pillow with WebP support.

    python3 tools/icon/gen_brand_icon.py [--logo PATH] [--preview-only]
"""

from __future__ import annotations

import argparse
import os

from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(REPO, "app", "src", "main", "res")
SRC_DEFAULT = os.path.join(os.path.dirname(__file__), "brand", "htg-logo-green-1024.png")

# ---------------------------------------------------------------- geometry
CANVAS_DP = 108.0            # the adaptive-icon canvas
SAFE_DP = 66.0               # the guaranteed-visible circle
CROP_FRACTION = 0.70         # of the logo canvas, centred on the mark
MARK_FIT = 0.985             # of the crop, so a sliver of green survives crop
FEATHER_FRACTION = 0.08      # of the crop side, the alpha ramp at its border
BANNER_FEATHER = 0.12        # of the mark side, on the wide banners
MONO_LO, MONO_HI = 60, 150   # luminance ramp that separates mark from canvas

# Legacy icons are the centre-72dp crop of the 108dp canvas, the same
# convention gen_icon.py set: the mark nearly fills the pre-O square.
LEGACY_DP = 48
FG_DP = 108
LEGACY = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
FG_PX = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def luminance(im: Image.Image) -> Image.Image:
    return im.convert("RGB").convert("L")


def solid_canvas(size: int, color: tuple) -> Image.Image:
    return Image.new("RGB", (size, size), color)


def feather_mask(size: int, fraction: float = FEATHER_FRACTION) -> Image.Image:
    """White inside, a short ramp to black at every edge."""
    m = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(m)
    ramp = max(2, int(size * fraction))
    for i in range(ramp):
        a = int(255 * i / ramp)
        d.rectangle([i, i, size - 1 - i, size - 1 - i], outline=a)
    return m.filter(ImageFilter.GaussianBlur(ramp / 3.0))


class Brand:
    """The logo, its measured mark, and the derived layers."""

    def __init__(self, path: str):
        self.logo = Image.open(path).convert("RGB")
        if self.logo.width != self.logo.height:
            raise SystemExit(f"the logo must be square, got {self.logo.size}")
        w = self.logo.width

        # The mark: everything clearly brighter than the canvas.
        lum = luminance(self.logo)
        mask = lum.point(lambda v: 255 if v > 80 else 0)
        bbox = mask.getbbox()
        if bbox is None:
            raise SystemExit("the logo has no mark in it")
        # Centre the crop on the mark's centre, not the canvas centre.
        cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
        side = w * CROP_FRACTION
        left, top = cx - side / 2, cy - side / 2
        self.crop_box = (round(left), round(top), round(left + side), round(top + side))

        # Scale the crop so the mark's corners stay inside the safe circle.
        hw = max(abs(bbox[0] - cx), abs(bbox[2] - cx)) / side
        hh = max(abs(bbox[1] - cy), abs(bbox[3] - cy)) / side
        corner = (hw * hw + hh * hh) ** 0.5
        self.crop_dp = min(CANVAS_DP, (SAFE_DP / 2) / corner * MARK_FIT)

        # The green the background layer wears: the crop's own border average.
        strip = 8
        x0, y0, x1, y1 = self.crop_box
        px = self.logo.load()
        samples = []
        for x in range(x0, x1, max(1, (x1 - x0) // 128)):
            for y in (y0, y1 - 1):
                samples.append(px[x, y])
        for y in range(y0, y1, max(1, (y1 - y0) // 128)):
            for x in (x0, x1 - 1):
                samples.append(px[x, y])
        self.green = tuple(sum(c[i] for c in samples) // len(samples) for i in range(3))

        # The crop's own border at its top and bottom: the banner canvas has
        # to meet these exactly, or the mark reads as a pasted square.
        def strip_avg(y):
            vals = [px[x, y] for x in range(x0, x1, max(1, (x1 - x0) // 256))]
            return tuple(sum(v[i] for v in vals) // len(vals) for i in range(3))

        self.crop_top = strip_avg(y0)
        self.crop_bottom = strip_avg(y1 - 1)

        # The neon accent, for text furniture: the keyboard's brightest green.
        accent_samples = [
            self.logo.getpixel((x, y))
            for y in range(0, w, 4)
            for x in range(0, w, 4)
            if (lambda p: p[1] > 150 and p[1] > p[0] * 1.25 and p[1] > p[2] * 1.15)(self.logo.getpixel((x, y)))
        ]
        self.accent = (
            tuple(sum(c[i] for c in accent_samples) // len(accent_samples) for i in range(3))
            if accent_samples
            else (108, 224, 138)
        )

    # ------------------------------------------------------------ layers

    def crop(self) -> Image.Image:
        return self.logo.crop(self.crop_box)

    def foreground(self, px: int) -> Image.Image:
        """The adaptive foreground: the feathered crop on the brand green."""
        fg = solid_canvas(px, self.green)
        side = round(px * self.crop_dp / CANVAS_DP)
        crop = self.crop().resize((side, side), Image.LANCZOS)
        mask = feather_mask(side)
        fg.paste(crop, ((px - side) // 2, (px - side) // 2), mask)
        out = fg.convert("RGBA")
        alpha = Image.new("L", (px, px), 0)
        alpha.paste(mask, ((px - side) // 2, (px - side) // 2))
        out.putalpha(alpha)
        return out

    def monochrome(self, px: int) -> Image.Image:
        """The themed icon: the mark alone, white on transparency."""
        crop = luminance(self.crop())
        lo, hi = MONO_LO, MONO_HI
        alpha = crop.point(lambda v: max(0, min(255, (v - lo) * 255 // (hi - lo))))
        mono = Image.new("RGBA", crop.size, (255, 255, 255, 0))
        mono.putalpha(alpha)
        out = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        side = round(px * self.crop_dp / CANVAS_DP)
        mono = mono.resize((side, side), Image.LANCZOS)
        out.paste(mono, ((px - side) // 2, (px - side) // 2), mono)
        return out

    def legacy(self, px: int) -> Image.Image:
        """The pre-O square: the centre-72dp view of the foreground."""
        im = solid_canvas(px, self.green)
        side = round(px * self.crop_dp / (CANVAS_DP * LEGACY_DP / 72.0))
        crop = self.crop().resize((side, side), Image.LANCZOS)
        im.paste(crop, ((px - side) // 2, (px - side) // 2), feather_mask(side))
        return im.convert("RGBA")

    def mark(self, px: int) -> Image.Image:
        """The press-kit mark: the crop as a crisp tile, on transparency.

        The mark keeps its own green canvas — it is part of the design — so
        the edge is sharp rather than feathered: a tile reads as intended,
        a half-faded square as a shadow box."""
        out = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        side = round(px * 0.92)
        crop = self.crop().resize((side, side), Image.LANCZOS)
        out.paste(crop, ((px - side) // 2, (px - side) // 2))
        return out

    def mono_mark(self, px: int, rgb: tuple) -> Image.Image:
        out = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        side = round(px * 0.92)
        crop = luminance(self.crop()).resize((side, side), Image.LANCZOS)
        alpha = crop.point(lambda v: max(0, min(255, (v - MONO_LO) * 255 // (MONO_HI - MONO_LO))))
        mark = Image.new("RGBA", (side, side), rgb + (0,))
        mark.putalpha(alpha)
        out.paste(mark, ((px - side) // 2, (px - side) // 2), mark)
        return out


# ---------------------------------------------------------------- writers


def write_webp(im: Image.Image, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "WEBP", quality=90, method=6)


def write_png(im: Image.Image, path: str, optimize: bool = True) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "PNG", optimize=optimize)


def background_xml(color: tuple) -> str:
    r, g, b = color
    return f"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <!-- The brand green the mark floats on; the foreground feather meets it. -->
    <path
        android:fillColor="#FF{r:02X}{g:02X}{b:02X}"
        android:pathData="M0,0h108v108h-108z" />
</vector>
"""


def adaptive_xml() -> str:
    return """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@mipmap/ic_launcher_fg" />
    <monochrome android:drawable="@mipmap/ic_launcher_monochrome" />
</adaptive-icon>
"""


# ---------------------------------------------------------------- furniture


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def pill(draw: ImageDraw.ImageDraw, xy: tuple, text: str, f: ImageFont.FreeTypeFont, stroke) -> None:
    x, y = xy
    l, t, r, b = draw.textbbox((x, y), text, font=f)
    pad = (b - t) // 2 + 10
    l, t, r, b = l - pad, t - pad, r + pad, b + pad
    h = b - t
    draw.rounded_rectangle([l, t, r, b], radius=h // 2, outline=stroke, width=2, fill=(255, 255, 255, 14))
    draw.text((x, y), text, font=f, fill=(255, 255, 255, 230))


def pills_row(im: Image.Image, labels: list, y: int, size: int) -> None:
    f = font(FONT_REG, size)
    d = ImageDraw.Draw(im, "RGBA")
    widths = []
    for s in labels:
        l, t, r, b = d.textbbox((0, 0), s, font=f)
        widths.append(r - l + 2 * ((b - t) // 2 + 10))
    total = sum(widths) + 24 * (len(labels) - 1)
    x = (im.width - total) // 2
    for s, w in zip(labels, widths):
        pill(d, (x, y), s, f, (255, 255, 255, 90))
        x += w + 24


def brand_canvas(brand: Brand, w: int, h: int, side: int, stacked: bool) -> Image.Image:
    """Flat brand green above and below the mark, its own gradient under it.

    Anchored at the mark's paste edges, so the feather has nothing left to
    hide: the canvas meets the crop's border in the same colour it finds
    there, at every point of the boundary."""
    y0 = round(h * 0.05) if stacked else (h - side) // 2
    y1 = y0 + side
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        if y <= y0:
            c = brand.crop_top
        elif y >= y1:
            c = brand.crop_bottom
        else:
            t = (y - y0) / max(1, side)
            c = tuple(round(brand.crop_top[i] + (brand.crop_bottom[i] - brand.crop_top[i]) * t) for i in range(3))
        px[0, y] = c
    return col.resize((w, h))


def banner(brand: Brand, w: int, h: int, logo_side: int, title_px: int, tag_px: int, pills: list | None, stacked: bool) -> Image.Image:
    """The one visual language every wide banner speaks: green, mark, wordmark.

    Everything below the mark is placed from the measured text boxes, so the
    gaps are gaps on every size, and the title never runs off the right edge:
    the side-by-side layout shrinks its wordmark until it fits."""
    im = brand_canvas(brand, w, h, round(logo_side), stacked)

    title = "HTG Keyboard"
    tag = "Private. Offline-first. Yours."
    margin = round(w * 0.04)

    # Shrink the wordmark until the text column fits, before anything is drawn.
    if not stacked:
        tx = round(logo_side * 0.4 + logo_side + logo_side * 0.3)
        while title_px > 24:
            if font(FONT_BOLD, title_px).getbbox(title)[2] <= w - margin - tx:
                break
            title_px -= 2
        tag_px = max(16, round(title_px * 0.38))
        side = round(logo_side)
        text_x = tx
    else:
        side = round(logo_side)
        text_x = w // 2

    # Where the mark sits: centred on the stack, or left of the text column.
    cx, cy = (w / 2, round(h * 0.05 + side / 2)) if stacked else (round(logo_side * 0.9), h / 2)

    # The mark: the seamless crop the launcher icon itself wears, feathered
    # into the same flat green — the mark's own neon glow is the only glow.
    # A synthetic halo behind it would only brighten the canvas the crop's
    # own border does not share, and the seam would be back.
    mark = brand.crop().resize((side, side), Image.LANCZOS)
    pos = (
        round(cx - side / 2),
        round(h * 0.05) if stacked else round(cy - side / 2),
    )
    im.paste(mark, pos, feather_mask(side, BANNER_FEATHER))

    d = ImageDraw.Draw(im, "RGBA")
    ft = font(FONT_BOLD, title_px)
    fs = font(FONT_REG, tag_px)
    if stacked:
        y = round(h * 0.05 + side + h * 0.045)
        d.text((text_x, y), title, font=ft, fill=(255, 255, 255), anchor="ma")
        y += round(title_px * 1.18) + round(h * 0.02)
        d.text((text_x, y), tag, font=fs, fill=(168, 216, 188), anchor="ma")
        if pills:
            y += round(tag_px * 2.2)
            pills_row(im, pills, y, round(tag_px * 0.9))
    else:
        d.text((text_x, round(h / 2 - title_px * 0.72)), title, font=ft, fill=(255, 255, 255), anchor="la")
        d.text((text_x, round(h / 2 + title_px * 0.72)), tag, font=fs, fill=(168, 216, 188), anchor="la")
    d.rectangle([0, h - 8, w, h], fill=brand.accent)
    return im


# ---------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--logo", default=SRC_DEFAULT, help="the 1024px source logo (default: the committed brand asset)")
    ap.add_argument("--preview-only", action="store_true", help="write nothing; describe what it would do")
    args = ap.parse_args()

    brand = Brand(args.logo)
    print(f"logo {args.logo}: mark crop {brand.crop_box}, {brand.crop_dp:.1f}dp of the 108dp canvas, green {brand.green}, accent {brand.accent}")
    if args.preview_only:
        return

    # --- the Android launcher icon, every density
    for dpi, px in FG_PX.items():
        write_webp(brand.foreground(px), os.path.join(RES, f"mipmap-{dpi}", "ic_launcher_fg.webp"))
        write_webp(brand.monochrome(px), os.path.join(RES, f"mipmap-{dpi}", "ic_launcher_monochrome.webp"))
    for dpi, px in LEGACY.items():
        write_webp(brand.legacy(px), os.path.join(RES, f"mipmap-{dpi}", "ic_launcher.webp"))
        write_webp(brand.legacy(px), os.path.join(RES, f"mipmap-{dpi}", "ic_launcher_round.webp"))

    with open(os.path.join(RES, "drawable", "ic_launcher_background.xml"), "w") as f:
        f.write(background_xml(brand.green))
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        with open(os.path.join(RES, "mipmap-anydpi-v26", name), "w") as f:
            f.write(adaptive_xml())

    # --- the store listing icons, full bleed
    store512 = brand.logo.resize((512, 512), Image.LANCZOS)
    write_png(store512, os.path.join(REPO, "app", "src", "main", "ic_launcher-playstore.png"))
    write_png(store512, os.path.join(REPO, "fastlane", "metadata", "android", "en-US", "images", "icon.png"))

    # --- the repo and docs brand art
    write_png(brand.logo, os.path.join(REPO, ".github", "media", "htg-logo.png"))
    write_png(store512, os.path.join(REPO, ".github", "media", "htg-icon.png"))
    write_png(brand.legacy(64), os.path.join(REPO, "docs", "public", "favicon.png"))
    write_png(store512, os.path.join(REPO, "docs", "src", "assets", "logo.png"))
    write_png(
        banner(brand, 1200, 630, 300, 78, 30, None, stacked=True),
        os.path.join(REPO, "docs", "public", "og-card.png"),
        optimize=False,
    )
    write_png(
        banner(brand, 1024, 500, 170, 66, 24, ["No ads", "On-device AI", "Roman Urdu first"], stacked=True),
        os.path.join(REPO, "fastlane", "metadata", "android", "en-US", "images", "featureGraphic.png"),
        optimize=False,
    )
    tv = banner(brand, 1280, 720, 300, 96, 34, None, stacked=False)
    write_png(tv, os.path.join(REPO, "fastlane", "metadata", "android", "en-US", "images", "tvBanner.png"), optimize=False)
    write_png(tv.resize((640, 360), Image.LANCZOS), os.path.join(RES, "drawable-xxxhdpi", "tv_banner.png"))
    write_png(tv.resize((320, 180), Image.LANCZOS), os.path.join(RES, "drawable-xhdpi", "tv_banner.png"))

    # --- the press kit, the PNGs a raster source can speak for
    kit = os.path.join(REPO, "docs", "public", "media-kit", "logo")
    write_png(brand.logo, os.path.join(kit, "icon-1024.png"))
    write_png(store512, os.path.join(kit, "icon-512.png"))
    for name, size in (("icon-rounded-1024.png", 1024), ("icon-rounded-512.png", 512)):
        im = brand.logo.resize((size, size), Image.LANCZOS).convert("RGBA")
        r = Image.new("L", (size, size), 0)
        ImageDraw.Draw(r).rounded_rectangle([0, 0, size - 1, size - 1], radius=round(size * 0.2), fill=255)
        im.putalpha(r)
        write_png(im, os.path.join(kit, name))
    write_png(brand.mark(1024), os.path.join(kit, "mark-on-dark.png"))
    write_png(brand.mark(1024), os.path.join(kit, "mark-on-light.png"))
    write_png(brand.mono_mark(1024, (255, 255, 255)), os.path.join(kit, "mark-mono-white.png"))
    write_png(brand.mono_mark(1024, (17, 24, 20)), os.path.join(kit, "mark-mono-black.png"))

    print("done: launcher layers, store icons, README mark, docs art, banners, press kit")


if __name__ == "__main__":
    main()
