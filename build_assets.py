#!/usr/bin/env python3
"""Build all visual assets for NEPA-PRO Talent Agency PWA."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers.pil import RoundedModuleDrawer, GappedSquareModuleDrawer
from qrcode.image.styles.colormasks import SolidFillColorMask
import math
import os

OUT = "/home/claude/talent-site/assets"
os.makedirs(OUT, exist_ok=True)

# Brand colors
ONYX = (10, 9, 8)            # near-black background
GOLD = (201, 169, 107)       # champagne gold
GOLD_HI = (212, 175, 55)     # hot gold accent
IVORY = (244, 237, 228)      # cream text
GOLD_DEEP = (158, 130, 75)   # deeper gold for depth

# Try to find a nice serif font on the system
SERIF_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
]
SANS_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]

def find_font(candidates):
    for p in candidates:
        if os.path.exists(p):
            return p
    return None

SERIF = find_font(SERIF_CANDIDATES)
SANS = find_font(SANS_CANDIDATES)
print(f"Serif: {SERIF}")
print(f"Sans:  {SANS}")


def five_point_star(cx, cy, r_outer, r_inner, rotation_deg=-90):
    """Return a list of (x,y) points for a 5-point star."""
    pts = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.radians(rotation_deg + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def make_icon(size, with_text=True):
    """Create a master icon at the given size."""
    # Render at 4x then downsample for smoothness
    scale = 4 if size <= 256 else 2
    s = size * scale
    img = Image.new("RGB", (s, s), ONYX)
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle vignette: paint a slightly lighter ring inset
    # Outer ring (thin gold border)
    border_w = max(2, s // 80)
    inset = s // 22
    # Faint outer rule
    draw.rectangle(
        [inset, inset, s - inset, s - inset],
        outline=(*GOLD, 70),
        width=border_w,
    )

    # Inner rule (double-line classical look)
    inset2 = inset + border_w * 4
    draw.rectangle(
        [inset2, inset2, s - inset2, s - inset2],
        outline=(*GOLD, 110),
        width=max(1, border_w // 2),
    )

    # Top star
    star_cy = int(s * 0.34)
    r_outer = int(s * 0.10)
    r_inner = int(s * 0.045)
    star_pts = five_point_star(s // 2, star_cy, r_outer, r_inner)
    # Glow under star
    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.polygon(star_pts, fill=(*GOLD_HI, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=s // 50))
    img.paste(glow, (0, 0), glow)
    # Crisp star on top
    draw.polygon(star_pts, fill=GOLD_HI)

    # Monogram N · P
    if with_text and SERIF:
        # Use a big serif for monogram
        try:
            mono_size = int(s * 0.34)
            font_mono = ImageFont.truetype(SERIF, mono_size)
        except Exception:
            font_mono = ImageFont.load_default()

        text = "N·P"
        bbox = draw.textbbox((0, 0), text, font=font_mono)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = (s - tw) // 2 - bbox[0]
        ty = int(s * 0.50) - bbox[1]
        draw.text((tx, ty), text, fill=GOLD, font=font_mono)

        # Wordmark beneath
        if SANS:
            try:
                word_size = max(10, int(s * 0.052))
                font_word = ImageFont.truetype(SANS, word_size)
            except Exception:
                font_word = ImageFont.load_default()
            wm = "TALENT"
            bbox2 = draw.textbbox((0, 0), wm, font=font_word)
            ww = bbox2[2] - bbox2[0]
            # Letter-space the wordmark by drawing chars individually
            tracked = " ".join(list(wm))  # space between letters
            bbox3 = draw.textbbox((0, 0), tracked, font=font_word)
            tww = bbox3[2] - bbox3[0]
            tx2 = (s - tww) // 2 - bbox3[0]
            ty2 = int(s * 0.83) - bbox3[1]
            draw.text((tx2, ty2), tracked, fill=GOLD, font=font_word)

            # Small horizontal rules flanking the wordmark
            rule_y = int(s * 0.855)
            rule_len = int(s * 0.10)
            gap = int(s * 0.02)
            left_end = tx2 - gap
            right_start = tx2 + tww + gap
            rule_w = max(1, s // 360)
            draw.line(
                [(left_end - rule_len, rule_y), (left_end, rule_y)],
                fill=GOLD, width=rule_w,
            )
            draw.line(
                [(right_start, rule_y), (right_start + rule_len, rule_y)],
                fill=GOLD, width=rule_w,
            )

    # Downsample
    img = img.resize((size, size), Image.LANCZOS)
    return img


# Icons & Apple touch icons
ICON_SIZES = [16, 32, 48, 76, 120, 152, 167, 180, 192, 256, 384, 512, 1024]
for sz in ICON_SIZES:
    icon = make_icon(sz, with_text=(sz >= 120))
    icon.save(f"{OUT}/icon-{sz}.png", optimize=True)
    print(f"  icon-{sz}.png")

# apple-touch-icon (default name)
make_icon(180, with_text=True).save(f"{OUT}/apple-touch-icon.png", optimize=True)
make_icon(180, with_text=True).save(f"{OUT}/apple-touch-icon-precomposed.png", optimize=True)

# Favicon ICO (multi-size)
fav_sizes = [16, 32, 48]
fav_imgs = [make_icon(s, with_text=False) for s in fav_sizes]
fav_imgs[0].save(
    f"{OUT}/favicon.ico",
    format="ICO",
    sizes=[(s, s) for s in fav_sizes],
    append_images=fav_imgs[1:],
)
print("  favicon.ico")


def make_og_card():
    """1200x630 Open Graph share card."""
    W, H = 1200, 630
    scale = 2
    s_w, s_h = W * scale, H * scale
    img = Image.new("RGB", (s_w, s_h), ONYX)
    draw = ImageDraw.Draw(img, "RGBA")

    # Background gradient: subtle radial gold glow top-right
    glow = Image.new("RGBA", (s_w, s_h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for r in range(800, 0, -40):
        alpha = int(28 * (1 - r / 800) ** 2)
        gdraw.ellipse(
            [s_w - 600 - r, -300 - r, s_w + 200 + r, 600 + r],
            fill=(*GOLD_HI, alpha),
        )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=80))
    img.paste(glow, (0, 0), glow)

    # Border (double-rule classical)
    inset = 60
    bw = 4
    draw.rectangle([inset, inset, s_w - inset, s_h - inset],
                   outline=(*GOLD, 180), width=bw)
    inset2 = inset + 18
    draw.rectangle([inset2, inset2, s_w - inset2, s_h - inset2],
                   outline=(*GOLD, 90), width=2)

    # Star top-center
    star_cy = 290
    sp = five_point_star(s_w // 2, star_cy, 90, 38)
    glow2 = Image.new("RGBA", (s_w, s_h), (0, 0, 0, 0))
    g2 = ImageDraw.Draw(glow2)
    g2.polygon(sp, fill=(*GOLD_HI, 110))
    glow2 = glow2.filter(ImageFilter.GaussianBlur(radius=30))
    img.paste(glow2, (0, 0), glow2)
    draw.polygon(sp, fill=GOLD_HI)

    # Eyebrow
    if SANS:
        eb_font = ImageFont.truetype(SANS, 28)
        eb = "  ".join(list("EST · NEW YORK · NEPA"))
        bbox = draw.textbbox((0, 0), eb, font=eb_font)
        tw = bbox[2] - bbox[0]
        draw.text(((s_w - tw) // 2 - bbox[0], 440 - bbox[1]),
                  eb, fill=GOLD, font=eb_font)

    # Headline (serif)
    if SERIF:
        h_font = ImageFont.truetype(SERIF, 150)
        line1 = "NEPA·PRO"
        bbox = draw.textbbox((0, 0), line1, font=h_font)
        tw = bbox[2] - bbox[0]
        draw.text(((s_w - tw) // 2 - bbox[0], 540 - bbox[1]),
                  line1, fill=IVORY, font=h_font)

        h2_font = ImageFont.truetype(SERIF, 80)
        line2 = "T A L E N T"
        bbox = draw.textbbox((0, 0), line2, font=h2_font)
        tw = bbox[2] - bbox[0]
        draw.text(((s_w - tw) // 2 - bbox[0], 760 - bbox[1]),
                  line2, fill=GOLD, font=h2_font)

    # Subhead
    if SANS:
        sub_font = ImageFont.truetype(SANS, 32)
        sub = "Acting & Casting Agency  ·  NYC  ·  Veteran Owned"
        bbox = draw.textbbox((0, 0), sub, font=sub_font)
        tw = bbox[2] - bbox[0]
        draw.text(((s_w - tw) // 2 - bbox[0], 920 - bbox[1]),
                  sub, fill=(*IVORY, 220), font=sub_font)

        url_font = ImageFont.truetype(SANS, 30)
        url = "talent.nepa-pro.com  ·  570·677·7971"
        bbox = draw.textbbox((0, 0), url, font=url_font)
        tw = bbox[2] - bbox[0]
        draw.text(((s_w - tw) // 2 - bbox[0], 1050 - bbox[1]),
                  url, fill=GOLD, font=url_font)

    # Long horizontal rule above url
    rule_y = 1010
    draw.line([(s_w // 2 - 200, rule_y), (s_w // 2 - 30, rule_y)],
              fill=GOLD, width=2)
    draw.line([(s_w // 2 + 30, rule_y), (s_w // 2 + 200, rule_y)],
              fill=GOLD, width=2)
    # Tiny diamond center
    cx, cy = s_w // 2, rule_y
    draw.polygon([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)],
                 fill=GOLD)

    img = img.resize((W, H), Image.LANCZOS)
    img.save(f"{OUT}/og-image.jpg", "JPEG", quality=92, optimize=True)
    img.save(f"{OUT}/og-image.png", "PNG", optimize=True)
    print("  og-image.jpg + og-image.png")


make_og_card()


def make_qr_code():
    """Build a branded QR code with logo overlay."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=20,
        border=2,
    )
    qr.add_data("https://talent.nepa-pro.com")
    qr.make(fit=True)

    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        color_mask=SolidFillColorMask(
            front_color=(10, 9, 8),
            back_color=(244, 237, 228),
        ),
    ).convert("RGB")

    # Resize to a clean square
    img = img.resize((1200, 1200), Image.LANCZOS)

    # Center logo overlay
    logo_size = 280
    logo = make_icon(logo_size, with_text=True)
    # Rounded mask
    mask = Image.new("L", (logo_size, logo_size), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, logo_size, logo_size], radius=44, fill=255)

    # White ring around logo for QR readability
    ring_size = logo_size + 40
    ring = Image.new("RGBA", (ring_size, ring_size), (244, 237, 228, 255))
    rmask = Image.new("L", (ring_size, ring_size), 0)
    rd = ImageDraw.Draw(rmask)
    rd.rounded_rectangle([0, 0, ring_size, ring_size], radius=60, fill=255)
    ring.putalpha(rmask)

    cx, cy = (img.width - ring_size) // 2, (img.height - ring_size) // 2
    img.paste(ring, (cx, cy), ring)
    lx, ly = (img.width - logo_size) // 2, (img.height - logo_size) // 2
    img.paste(logo, (lx, ly), mask)

    img.save(f"{OUT}/qr-code.png", "PNG", optimize=True)
    print("  qr-code.png")

    # Also make a framed presentation version
    framed = Image.new("RGB", (1400, 1700), ONYX)
    fdraw = ImageDraw.Draw(framed, "RGBA")
    # Border
    fdraw.rectangle([40, 40, 1360, 1660], outline=(*GOLD, 180), width=4)
    fdraw.rectangle([56, 56, 1344, 1644], outline=(*GOLD, 90), width=2)
    # Place QR
    framed.paste(img.resize((1100, 1100), Image.LANCZOS), (150, 130))
    # Caption
    if SERIF:
        cf = ImageFont.truetype(SERIF, 80)
        text = "NEPA·PRO"
        bb = fdraw.textbbox((0, 0), text, font=cf)
        tw = bb[2] - bb[0]
        fdraw.text(((1400 - tw) // 2 - bb[0], 1290 - bb[1]),
                   text, fill=IVORY, font=cf)
    if SANS:
        sf = ImageFont.truetype(SANS, 36)
        sub = "T  A  L  E  N  T   A  G  E  N  C  Y"
        bb = fdraw.textbbox((0, 0), sub, font=sf)
        tw = bb[2] - bb[0]
        fdraw.text(((1400 - tw) // 2 - bb[0], 1410 - bb[1]),
                   sub, fill=GOLD, font=sf)
        sf2 = ImageFont.truetype(SANS, 30)
        sub2 = "talent.nepa-pro.com"
        bb = fdraw.textbbox((0, 0), sub2, font=sf2)
        tw = bb[2] - bb[0]
        fdraw.text(((1400 - tw) // 2 - bb[0], 1490 - bb[1]),
                   sub2, fill=(*IVORY, 200), font=sf2)
        sf3 = ImageFont.truetype(SANS, 30)
        sub3 = "570 · 677 · 7971"
        bb = fdraw.textbbox((0, 0), sub3, font=sf3)
        tw = bb[2] - bb[0]
        fdraw.text(((1400 - tw) // 2 - bb[0], 1560 - bb[1]),
                   sub3, fill=GOLD, font=sf3)
    framed.save(f"{OUT}/qr-code-framed.png", "PNG", optimize=True)
    print("  qr-code-framed.png")


make_qr_code()
print("\nDone.")
