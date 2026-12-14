#!/usr/bin/env python3
"""Generate 1000x1500 Pinterest pins and the RSS 2.0 feeds that publish them.

Local files only. Heroes are read from this repo. Off-site URLs are rejected.
Copy stays spec-based: no testing claims on the images or in the feeds.

Run from anywhere:
    python3 scripts/generate_pinterest_pins.py
    python3 scripts/generate_pinterest_pins.py --contact-sheet /path/sheet.png
    python3 scripts/generate_pinterest_pins.py --contact-sheet /path/sheet.png --slugs slug-a slug-b
    """

from __future__ import annotations

import argparse
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import brotli  # noqa: F401  -- fontTools needs it to read woff2
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageOps

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "images" / "pins"
FEED_DIR = REPO / "feeds"
SITE = "https://smartdeskdojo.com"

W, H = 1000, 1500
PHOTO_H = 860
TITLE_SIZE = 64
SUBTITLE_SIZE = 34
EYEBROW_SIZE = 22
BADGE_SIZE = 20

BG = (9, 9, 11)
WHITE = (244, 244, 245)
CYAN = (0, 242, 254)
CYAN_DIM = (0, 242, 254)
MUTED = (212, 212, 216)
BLUE = (79, 172, 254)

# Research-only. These phrases are rejected in titles, callouts, and feed copy.
BANNED = (
    "tested",
    "hands-on",
    "hands on",
    "we tried",
    "hours of testing",
    "spilled coffees",
    "spilled coffee",
    "noise tests",
    "noise test",
)

# Explicit breaks reconstruct the pin title exactly when joined with spaces.
# Widths were measured against Montserrat 900 at TITLE_SIZE.
PINS = [
    {
        "slug": "pin-portable-desk-setup-2026",
        "article": "articles/portable-desk-setup-work-from-anywhere-2026.html",
        "image": "portable-desk-setup-hero.webp",
        "eyebrow": "PORTABLE DESK",
        "title": "Portable Desk Setup 2026",
        "lines": ["Portable Desk", "Setup 2026"],
        "subtitle": "Eye-level stand, second screen",
        "description": (
            "A packable kit for a kitchen table or a hotel desk. Fold-flat stand, "
            "15.6-inch portable monitor, slim keyboard, and one 100W charger. "
            "Listings checked December 14, 2026."
        ),
        "pub": "Mon, 14 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
    },
    {
        "slug": "pin-hall-effect-keyboards-2026",
        "article": "articles/hall-effect-keyboards-productivity-2026.html",
        "image": "hall-effect-keyboard-hero.webp",
        "eyebrow": "HALL EFFECT KEYBOARDS",
        "title": "Best Hall Effect Keyboards 2026",
        "lines": ["Best Hall Effect", "Keyboards 2026"],
        "subtitle": "Actuation range, layout, and software",
        "description": (
            "Hall effect keyboards compared on actuation range, layout, and software. "
            "Published ranges span 0.01 mm to 4.0 mm across 60%, 75%, and 98-key boards, "
            "with a named driver for each model."
        ),
        "pub": "Sat, 12 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
    },
    {
        "slug": "pin-budget-standing-desks-2026",
        "article": "articles/best-budget-standing-desks-under-300-2026.html",
        "image": "budget-standing-desks-hero.jpg",
        "eyebrow": "BUDGET DESKS",
        "title": "Best Budget Standing Desks Under $300 (2026)",
        "lines": ["Best Budget Standing", "Desks Under $300 (2026)"],
        "subtitle": "Motor count, height range, and capacity",
        "description": (
            "Amazon standing desks under $300 compared on motor count, listed height "
            "range, and weight capacity. Single-motor frames cluster near 28 to 47 inches; "
            "the FlexiSpot E6 lists 23.6 to 48.8 inches and 220 lb."
        ),
        "pub": "Sat, 12 Dec 2026 16:05:00 GMT",
        "feed": "standing",
    },
    {
        "slug": "pin-ultrawide-desk-depth-2026",
        "article": "articles/depth-dilemma-ultrawide-desks.html",
        "image": "depth-dilemma-ultrawide.jpg",
        "eyebrow": "DESK DEPTH",
        "title": "Best Desk Depth for 49-Inch Ultrawides",
        "lines": ["Best Desk Depth for", "49-Inch Ultrawides"],
        "subtitle": "24-, 28-, and 30-inch desks compared",
        "description": (
            "24-, 28-, and 30-inch desks compared for a 49-inch ultrawide. "
            "Eye-to-screen distance runs about 12 to 20 inches, and the 28- and "
            "30-inch profiles call for a monitor arm."
        ),
        "pub": "Sat, 12 Dec 2026 16:00:00 GMT",
        "feed": "standing",
    },
    {
        "slug": "pin-anc-headphones-2026",
        "article": "articles/best-noise-canceling-headphones-wfh-2026.html",
        "image": "headphones-hero.jpg",
        "eyebrow": "ANC HEADPHONES",
        "title": "Best ANC Headphones for WFH (2026)",
        "lines": ["Best ANC Headphones", "for WFH (2026)"],
        "subtitle": "Battery life, ANC, and call mics",
        "description": (
            "Noise-canceling headphones compared on adaptive ANC, battery life, and "
            "call microphones. The Sony WH-1000XM6 samples the room 700 times a second, "
            "and the Soundcore Space One lists 40 hours."
        ),
        "pub": "Sat, 12 Dec 2026 16:10:00 GMT",
        "feed": "ergonomic",
    },
    {
        "slug": "pin-vertical-ergonomic-mice-2026",
        "article": "articles/best-vertical-ergonomic-mice-2026.html",
        "image": "ergonomic-mouse-hero.jpg",
        "eyebrow": "VERTICAL MICE",
        "title": "Best Vertical & Ergonomic Mice 2026",
        "lines": ["Best Vertical &", "Ergonomic Mice 2026"],
        "subtitle": "Vertical angle, hand size, and DPI",
        "description": (
            "Vertical and ergonomic mice compared on vertical angle, hand size, and DPI. "
            "Listed angles run from 57 to 71.7 degrees, with sensors from 1,600 to 16,000 DPI."
        ),
        "pub": "Sat, 12 Dec 2026 16:05:00 GMT",
        "feed": "ergonomic",
    },
    {
        "slug": "pin-ergonomic-chairs-under-500-2026",
        "article": "articles/best-ergonomic-chairs-under-500-2026.html",
        "image": "ergonomic-chair-hero.jpg",
        "centering": (0.18, 0.5),
        "eyebrow": "ERGONOMIC CHAIRS",
        "title": "Best Ergonomic Chairs Under $500 (2026)",
        "lines": ["Best Ergonomic Chairs", "Under $500 (2026)"],
        "subtitle": "Mesh backrests, warranties, and adjustability",
        "description": (
            "Ergonomic chairs under $500 compared on mesh backrests, warranty length, "
            "and adjustability. Haworth and Steelcase list 12-year warranties; Sihoo "
            "lists 5 years with 4D armrests."
        ),
        "pub": "Sat, 12 Dec 2026 16:00:00 GMT",
        "feed": "ergonomic",
    },
    {
        "slug": "pin-standing-desks-2026",
        "article": "articles/standing-desk-revolution-2026.html",
        "image": "standing-desk-hero.jpg",
        "eyebrow": "STANDING DESKS",
        "title": "Best Standing Desks 2026: Top 3 Compared",
        "lines": ["Best Standing Desks", "2026: Top 3 Compared"],
        "subtitle": "Lift capacity, height range, and warranty",
        "description": (
            "Uplift V3, FlexiSpot E7 Pro, and Branch Duo compared on lift capacity, "
            "height range, noise, and warranty. A 2026 research shortlist of sit-stand "
            "desks, including published notes on stability."
        ),
        "pub": "Fri, 11 Dec 2026 12:05:00 GMT",
        "feed": "standing",
    },
    {
        "slug": "pin-cable-management-2026",
        "article": "articles/standing-desk-cable-management-guide-2026.html",
        # The visible hero <img> is hosted off-site. og:image points at
        # standing-desk-hero.jpg, already used by the standing-desk pin.
        # This pin uses the article's on-site under-desk power photo.
        "image": "desk-power-hero.jpg",
        "eyebrow": "CABLE ROUTING",
        "title": "Standing Desk Cable Management: Slack Math & Clean Routing",
        "lines": [
            "Standing Desk",
            "Cable Management:",
            "Slack Math &",
            "Clean Routing",
        ],
        "subtitle": "Slack math for the full height range",
        "description": (
            "How much slack a sit-stand desk needs so cables stay connected across "
            "the full height range. Trays, clips, and raceways, from reusable ties "
            "to an enclosed channel."
        ),
        "pub": "Fri, 11 Dec 2026 12:00:00 GMT",
        "feed": "standing",
    },
    {
        "slug": "pin-desk-mats-2026",
        "article": "articles/best-desk-mats-mousepads-2026.html",
        "image": "desk-mat-hero.webp",
        "eyebrow": "DESK MATS",
        "title": "Best Desk Mats & Mousepads 2026: Size & Surface Guide",
        "lines": ["Best Desk Mats &", "Mousepads 2026:", "Size & Surface Guide"],
        "subtitle": "Size, surface, and edge construction",
        "description": (
            "Desk mat size, surface, and edge construction for a standard 24- to "
            "30-inch desk. Wool felt, vegan leather, and cloth pads compared on "
            "published dimensions and materials."
        ),
        "pub": "Fri, 11 Dec 2026 12:05:00 GMT",
        "feed": "ergonomic",
    },
    {
        "slug": "pin-office-chair-mats-2026",
        "article": "articles/office-chair-mats-hardwood-vs-carpet-guide.html",
        "image": "chair-mat-hero.jpg",
        "eyebrow": "CHAIR MATS",
        "title": "Best Office Chair Mats for Hardwood & Carpet (2026)",
        "lines": ["Best Office Chair Mats", "for Hardwood & Carpet", "(2026)"],
        "subtitle": "Polycarbonate for hardwood and carpet",
        "description": (
            "Polycarbonate chair mats for hardwood and studded mats for carpet, "
            "with the size and thickness printed on each listing. Floortex, Amazon "
            "Basics, Gorilla Grip, and OFM Essentials sorted by floor."
        ),
        "pub": "Fri, 11 Dec 2026 12:00:00 GMT",
        "feed": "ergonomic",
    },
    {
        "slug": "pin-monitor-light-bars-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "image": "monitor-light-bar-hero.webp",
        "eyebrow": "LIGHT BARS",
        "title": "Best Monitor Light Bars 2026: BenQ Halo 2 vs Quntis PRO+",
        "lines": ["Best Monitor Light Bars", "2026: BenQ Halo 2", "vs Quntis PRO+"],
        "subtitle": "Published CRI, temperature, and pattern",
        "description": (
            "BenQ ScreenBar Halo 2 and Quntis ScreenLinear PRO+ compared on published "
            "CRI, color temperature, and lighting pattern. A research guide to monitor "
            "light bars from budget bars to backlight models."
        ),
        "pub": "Fri, 11 Dec 2026 12:15:00 GMT",
        "feed": "battlestation",
    },
    {
        "slug": "pin-monitor-arms-2026",
        "article": "articles/best-monitor-arms-2026.html",
        "image": "monitor-arm-hero.jpg",
        "eyebrow": "MONITOR ARMS",
        "title": "Best Monitor Arms 2026: Ultrawide Weight & Stability Guide",
        "lines": ["Best Monitor Arms 2026:", "Ultrawide Weight &", "Stability Guide"],
        "subtitle": "Rated weight, sag, and range of motion",
        "description": (
            "Single, dual, and ultrawide monitor arms compared on rated weight, sag, "
            "and range of motion. Manufacturer capacity notes for heavy panels and "
            "a sit-stand eyeline."
        ),
        "pub": "Fri, 11 Dec 2026 12:10:00 GMT",
        "feed": "battlestation",
    },
    {
        "slug": "pin-usbc-monitors-2026",
        "article": "articles/best-monitors-work-from-home-coding-2026.html",
        "image": "best-monitors-wfh-coding-hero.webp",
        "eyebrow": "USB-C MONITORS",
        "title": "Best USB-C Monitors for WFH & Coding (2026)",
        "lines": ["Best USB-C Monitors for", "WFH & Coding (2026)"],
        "subtitle": "Charging watts and text sharpness",
        "description": (
            "Seven work-from-home and coding monitors compared on USB-C charging watts, "
            "resolution, and text sharpness. One-cable picks matched to the wattage "
            "printed on the laptop charger."
        ),
        "pub": "Fri, 11 Dec 2026 12:05:00 GMT",
        "feed": "battlestation",
    },
    {
        "slug": "pin-laptop-screen-extenders-2026",
        "article": "articles/laptop-screen-extenders-2026.html",
        "image": "screen-extender-hero.jpg",
        "eyebrow": "SCREEN EXTENDERS",
        "title": "Turn One Laptop Into a Triple-Screen Setup (2026 Guide)",
        "lines": ["Turn One Laptop Into", "a Triple-Screen Setup", "(2026 Guide)"],
        "subtitle": "Panel size, power, and hinge design",
        "description": (
            "Dual, triple, and quad laptop screen extenders compared on panel size, "
            "single-cable power, and hinge design. A 2026 research guide to a "
            "multi-screen laptop setup."
        ),
        "pub": "Fri, 11 Dec 2026 12:00:00 GMT",
        "feed": "battlestation",
    },
    {
        "slug": "pin-walking-pads-2026",
        "article": "articles/active-workstation-walking-pads-2026.html",
        "image": "walking-pad-hero.jpg",
        "eyebrow": "WALKING PADS",
        "title": "Best Under-Desk Walking Pads for Standing Desks (2026)",
        "lines": ["Best Under-Desk", "Walking Pads for", "Standing Desks (2026)"],
        "subtitle": "Motor, capacity, speed, and noise",
        "description": (
            "Under-desk walking pads compared on motor type, weight capacity, speed, "
            "and published noise ratings. Goplus, WalkingPad, and compact pads sized "
            "to sit under a standing desk."
        ),
        "pub": "Fri, 11 Dec 2026 12:00:00 GMT",
        "feed": "walking",
    },
]

FEEDS = [
    {
        "id": "standing",
        "filename": "pinterest-standing-desks.xml",
        "title": "Smart Desk Dojo: Standing Desks",
        "description": (
            "Research guides to standing desks, sit-stand cable routing, budget desks "
            "under $300, and ultrawide desk depth from Smart Desk Dojo."
        ),
    },
    {
        "id": "ergonomic",
        "filename": "pinterest-ergonomic-home-office.xml",
        "title": "Smart Desk Dojo: Ergonomic Home Office",
        "description": (
            "Research guides to desk mats, mousepads, office chair mats, vertical mice, "
            "ergonomic chairs, and noise-canceling headphones from Smart Desk Dojo."
        ),
    },
    {
        "id": "battlestation",
        "filename": "pinterest-wfh-battlestation.xml",
        "title": "Smart Desk Dojo: WFH Battlestation",
        "description": (
            "Research guides to monitor light bars, monitor arms, USB-C monitors, "
            "laptop screen extenders, and hall effect keyboards from Smart Desk Dojo."
        ),
    },
    {
        "id": "walking",
        "filename": "pinterest-walking-pads.xml",
        "title": "Smart Desk Dojo: Walking Pads",
        "description": (
            "Research guides to under-desk walking pads for standing desks "
            "from Smart Desk Dojo."
        ),
    },
]


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def reject_banned(label: str, text: str) -> None:
    lowered = text.lower()
    for phrase in BANNED:
        if phrase in lowered:
            die(f"{label} contains banned phrase {phrase!r}: {text}")


def joined_title(lines: list[str]) -> str:
    return " ".join(lines)


def load_face(woff2: Path, size: int) -> ImageFont.FreeTypeFont:
    font = TTFont(str(woff2))
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    font.close()
    buf.seek(0)
    return ImageFont.truetype(buf, size)


def local_image(relative: str) -> Path:
    if relative.startswith(("http://", "https://", "//")):
        die(f"refusing off-site image: {relative}")
    path = (REPO / relative).resolve()
    if REPO not in path.parents:
        die(f"image path escapes the repo: {relative}")
    if not path.is_file():
        die(f"missing on-site image: {relative}")
    return path


def cover(src: Image.Image, size: tuple[int, int], centering: tuple[float, float]) -> Image.Image:
    """Aspect-preserving cover crop. Never stretches."""
    return ImageOps.fit(
        src.convert("RGB"),
        size,
        method=Image.Resampling.LANCZOS,
        centering=centering,
    )


def smoothstep(t: float) -> float:
    return t * t * (3 - 2 * t)


def build_canvas(photo: Image.Image) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), (*BG, 255))
    canvas.paste(photo.convert("RGBA"), (0, 0))
    fade = 200
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for i in range(fade):
        t = smoothstep(i / (fade - 1))
        y = PHOTO_H - fade + i
        draw.line([(0, y), (W, y)], fill=(*BG, int(255 * t)))
    draw.rectangle([0, PHOTO_H, W, H], fill=(*BG, 255))
    return Image.alpha_composite(canvas, overlay).convert("RGB")


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def draw_tracked(
    draw: ImageDraw.ImageDraw,
    center_x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    tracking: int,
) -> int:
    widths = [text_width(draw, ch, font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = center_x - total / 2
    height = 0
    for ch, width in zip(text, widths):
        box = draw.textbbox((x, y), ch, font=font, anchor="lt")
        draw.text((x, y), ch, font=font, fill=fill, anchor="lt")
        height = max(height, box[3] - y)
        x += width + tracking
    return int(height)


def draw_rule(draw: ImageDraw.ImageDraw, cx: int, y: int, width: int = 88, height: int = 6) -> None:
    left = cx - width // 2
    for i in range(width):
        t = i / max(width - 1, 1)
        color = (
            int(CYAN[0] + (BLUE[0] - CYAN[0]) * t),
            int(CYAN[1] + (BLUE[1] - CYAN[1]) * t),
            int(CYAN[2] + (BLUE[2] - CYAN[2]) * t),
        )
        draw.line([(left + i, y), (left + i, y + height)], fill=color)


def make_pin(
    pin: dict,
    title_font: ImageFont.FreeTypeFont,
    subtitle_font: ImageFont.FreeTypeFont,
    eyebrow_font: ImageFont.FreeTypeFont,
    badge_font: ImageFont.FreeTypeFont,
) -> Path:
    if joined_title(pin["lines"]) != pin["title"]:
        die(f"{pin['slug']}: line breaks do not rebuild the title")
    for label, text in (
        ("title", pin["title"]),
        ("subtitle", pin["subtitle"]),
        ("eyebrow", pin["eyebrow"]),
        ("description", pin["description"]),
    ):
        reject_banned(f"{pin['slug']} {label}", text)
    if len(pin["description"]) > 400:
        die(f"{pin['slug']} description is {len(pin['description'])} chars")

    src = Image.open(local_image(pin["image"]))
    centering = pin.get("centering", (0.5, 0.5))
    photo = cover(src, (W, PHOTO_H), centering)
    canvas = build_canvas(photo)
    draw = ImageDraw.Draw(canvas)

    # Measure the text block, then center it in the solid panel above the badge.
    probe = ImageDraw.Draw(Image.new("RGB", (W, H), BG))
    line_gap = 8
    title_boxes = []
    for line in pin["lines"]:
        box = probe.textbbox((0, 0), line, font=title_font)
        width = box[2] - box[0]
        if width > W - 72:
            die(f"{pin['slug']} title line is {width}px wide: {line}")
        title_boxes.append(box)
    title_line_h = max(box[3] - box[1] for box in title_boxes) + line_gap
    sub_box = probe.textbbox((0, 0), pin["subtitle"], font=subtitle_font)
    if sub_box[2] - sub_box[0] > W - 72:
        die(f"{pin['slug']} subtitle is too wide")
    eyebrow_h = 28
    rule_h = 6
    block_h = eyebrow_h + 16 + rule_h + 22 + title_line_h * len(pin["lines"]) + 18 + (sub_box[3] - sub_box[1])

    badge_text = "SMARTDESKDOJO.COM"
    badge_tw = text_width(probe, badge_text, badge_font)
    badge_h = 44
    badge_w = badge_tw + 44
    badge_top = H - 36 - badge_h
    top_bound = PHOTO_H + 28
    bottom_bound = badge_top - 28
    y = top_bound + max(0, (bottom_bound - top_bound - block_h) // 2)

    draw_tracked(draw, W // 2, y, pin["eyebrow"], eyebrow_font, CYAN, tracking=3)
    y += eyebrow_h + 16
    draw_rule(draw, W // 2, y, width=88, height=rule_h)
    y += rule_h + 22

    for line in pin["lines"]:
        draw.text((W // 2, y), line, font=title_font, fill=WHITE, anchor="mt")
        y += title_line_h
    y += 10
    draw.text((W // 2, y), pin["subtitle"], font=subtitle_font, fill=CYAN_DIM, anchor="mt")

    badge_left = (W - badge_w) // 2
    draw.rounded_rectangle(
        [badge_left, badge_top, badge_left + badge_w, badge_top + badge_h],
        radius=badge_h // 2,
        outline=(0, 150, 160),
        width=2,
    )
    draw.text(
        (W // 2, badge_top + badge_h // 2),
        badge_text,
        font=badge_font,
        fill=MUTED,
        anchor="mm",
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / f"{pin['slug']}.jpg"
    canvas.save(dest, "JPEG", quality=92, subsampling=0, optimize=True)
    saved = Image.open(dest)
    if saved.size != (W, H) or saved.format != "JPEG":
        die(f"{dest.name} saved as {saved.format} {saved.size}")
    print(f"  {dest.relative_to(REPO)}  {dest.stat().st_size} bytes  from {pin['image']}")
    return dest


def xml_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def write_feeds(images: dict[str, Path]) -> list[Path]:
    FEED_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    by_feed: dict[str, list[dict]] = {feed["id"]: [] for feed in FEEDS}
    for pin in PINS:
        by_feed[pin["feed"]].append(pin)

    for feed in FEEDS:
        items = by_feed[feed["id"]]
        if not items:
            die(f"feed {feed['filename']} has no items")
        reject_banned(feed["filename"], feed["description"])
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom">',
            "  <channel>",
            f"    <title>{xml_escape(feed['title'])}</title>",
            f"    <link>{SITE}/</link>",
            f"    <description>{xml_escape(feed['description'])}</description>",
            "    <language>en-us</language>",
            f"    <lastBuildDate>{items[0]['pub']}</lastBuildDate>",
            (
                f'    <atom:link href="{SITE}/feeds/{feed["filename"]}" '
                'rel="self" type="application/rss+xml"/>'
            ),
        ]
        for pin in items:
            image = images[pin["slug"]]
            length = image.stat().st_size
            url = f"{SITE}/articles/{Path(pin['article']).name}"
            image_url = f"{SITE}/images/pins/{pin['slug']}.jpg"
            reject_banned(pin["slug"], pin["description"])
            lines.extend(
                [
                    "    <item>",
                    f"      <title>{xml_escape(pin['title'])}</title>",
                    f"      <link>{url}</link>",
                    f'      <guid isPermaLink="true">{url}</guid>',
                    f"      <pubDate>{pin['pub']}</pubDate>",
                    f"      <description>{xml_escape(pin['description'])}</description>",
                    (
                        f'      <enclosure url="{image_url}" length="{length}" '
                        'type="image/jpeg"/>'
                    ),
                    (
                        f'      <media:content url="{image_url}" medium="image" '
                        'type="image/jpeg" width="1000" height="1500"/>'
                    ),
                    "    </item>",
                ]
            )
        lines.extend(["  </channel>", "</rss>", ""])
        dest = FEED_DIR / feed["filename"]
        dest.write_text("\n".join(lines), encoding="utf-8")
        written.append(dest)
        print(f"  {dest.relative_to(REPO)}  {len(items)} items")
    return written


def validate(feeds: list[Path]) -> None:
    config = (REPO / "_config.yml").read_text(encoding="utf-8")
    exclude = re.search(r"exclude:\s*\n((?:\s+-\s+.+\n)*)", config)
    if exclude and re.search(r"(?i)\bfeeds\b", exclude.group(1)):
        die("_config.yml excludes feeds/")
    sitemap = (REPO / "sitemap.xml").read_text(encoding="utf-8")
    if "/feeds/" in sitemap or "pinterest-" in sitemap:
        die("sitemap.xml must not list the Pinterest feeds")
    index = (REPO / "index.html").read_text(encoding="utf-8")
    if 'name="p:domain_verify" content="40215d6cff65fa174d5f2e7fec105350"' not in index:
        die("index.html is missing the Pinterest domain verify tag")

    media = "{http://search.yahoo.com/mrss/}"
    atom = "{http://www.w3.org/2005/Atom}"
    date_re = re.compile(r"^[A-Z][a-z]{2}, \d{2} [A-Z][a-z]{2} \d{4} \d{2}:\d{2}:\d{2} GMT$")
    seen = 0
    for feed_path in feeds:
        raw = feed_path.read_text(encoding="utf-8")
        if 'xmlns:media="http://search.yahoo.com/mrss/"' not in raw:
            die(f"{feed_path.name} missing xmlns:media")
        if 'xmlns:atom="http://www.w3.org/2005/Atom"' not in raw:
            die(f"{feed_path.name} missing xmlns:atom")
        root = ET.parse(feed_path).getroot()
        if root.tag != "rss" or root.attrib.get("version") != "2.0":
            die(f"{feed_path.name} is not RSS 2.0")
        channel = root.find("channel")
        if channel is None:
            die(f"{feed_path.name} missing channel")
        items = channel.findall("item")
        pubs = []
        for item in items:
            seen += 1
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            guid = item.find("guid")
            pub = (item.findtext("pubDate") or "").strip()
            description = (item.findtext("description") or "").strip()
            enclosure = item.find("enclosure")
            media_el = item.find(f"{media}content")
            if not title or not link or guid is None or not pub or not description:
                die(f"{feed_path.name} item is missing a required field")
            if not link.startswith(f"{SITE}/articles/") or not link.endswith(".html"):
                die(f"bad link: {link}")
            if guid.attrib.get("isPermaLink") != "true" or (guid.text or "").strip() != link:
                die(f"guid does not match link: {link}")
            if not date_re.match(pub):
                die(f"bad pubDate: {pub}")
            pubs.append(pub)
            if len(description) > 400 or len(description) < 40:
                die(f"description length {len(description)} for {link}")
            reject_banned(link, f"{title} {description}")
            if enclosure is None or media_el is None:
                die(f"missing enclosure or media:content for {link}")
            image_url = enclosure.attrib.get("url", "")
            filename = image_url.rsplit("/", 1)[-1]
            image_path = OUT_DIR / filename
            if not image_path.is_file():
                die(f"missing image {filename}")
            size = image_path.stat().st_size
            if enclosure.attrib.get("length") != str(size):
                die(f"enclosure length {enclosure.attrib.get('length')} != {size} for {filename}")
            if enclosure.attrib.get("type") != "image/jpeg":
                die(f"enclosure type for {filename}")
            if media_el.attrib.get("url") != image_url:
                die(f"media:content url mismatch for {filename}")
            if media_el.attrib.get("medium") != "image":
                die(f"media medium for {filename}")
            if media_el.attrib.get("type") != "image/jpeg":
                die(f"media type for {filename}")
            if media_el.attrib.get("width") != "1000" or media_el.attrib.get("height") != "1500":
                die(f"media dimensions for {filename}")
            with Image.open(image_path) as img:
                if img.size != (1000, 1500) or img.format != "JPEG":
                    die(f"{filename} is {img.format} {img.size}")
        if pubs != sorted(pubs, reverse=True):
            die(f"{feed_path.name} pubDates are not strictly newest-first")
        if len(set(pubs)) != len(pubs):
            die(f"{feed_path.name} has duplicate pubDates")
        self_link = channel.find(f"{atom}link")
        if self_link is None or self_link.attrib.get("rel") != "self":
            die(f"{feed_path.name} missing atom:link")
    if seen != len(PINS):
        die(f"expected {len(PINS)} items, parsed {seen}")
    print(f"validated {len(feeds)} feeds, {seen} items, enclosure lengths match files")


def contact_sheet(images: dict[str, Path], dest: Path, pins: list[dict] | None = None) -> None:
    pins = list(PINS if pins is None else pins)
    if not pins:
        die("contact sheet has no pins")
    font = load_face(REPO / "assets/fonts/montserrat-latin-800.woff2", 18)
    small = load_face(REPO / "assets/fonts/montserrat-latin-800.woff2", 15)
    thumb_w, thumb_h = 400, 600
    label_h = 72
    gap = 24
    pad = 32
    cols = 3
    rows = (len(pins) + cols - 1) // cols
    sheet_w = pad * 2 + cols * thumb_w + (cols - 1) * gap
    sheet_h = pad * 2 + rows * (thumb_h + label_h) + (rows - 1) * gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), BG)
    draw = ImageDraw.Draw(sheet)
    for index, pin in enumerate(pins):
        col, row = index % cols, index // cols
        x = pad + col * (thumb_w + gap)
        y = pad + row * (thumb_h + label_h + gap)
        thumb = cover(Image.open(images[pin["slug"]]), (thumb_w, thumb_h), (0.5, 0.5))
        sheet.paste(thumb, (x, y))
        name = f"{pin['slug']}.jpg"
        draw.text((x + thumb_w / 2, y + thumb_h + 16), name, font=font, fill=WHITE, anchor="mt")
        draw.text((x + thumb_w / 2, y + thumb_h + 42), pin["eyebrow"], font=small, fill=CYAN, anchor="mt")
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, "PNG", optimize=True)
    print(f"  contact sheet {dest}  {dest.stat().st_size} bytes")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--contact-sheet",
        type=Path,
        help="Write a labeled 3-column PNG of the pins",
    )
    parser.add_argument(
        "--slugs",
        nargs="+",
        help="Limit the contact sheet to these pin slugs, in the given order",
    )
    args = parser.parse_args()

    fonts = REPO / "assets/fonts"
    title_font = load_face(fonts / "montserrat-latin-900.woff2", TITLE_SIZE)
    subtitle_font = load_face(fonts / "montserrat-latin-800.woff2", SUBTITLE_SIZE)
    eyebrow_font = load_face(fonts / "montserrat-latin-800.woff2", EYEBROW_SIZE)
    badge_font = load_face(fonts / "montserrat-latin-800.woff2", BADGE_SIZE)

    print("pins")
    images = {}
    for pin in PINS:
        images[pin["slug"]] = make_pin(pin, title_font, subtitle_font, eyebrow_font, badge_font)
    print("feeds")
    feeds = write_feeds(images)
    validate(feeds)
    if args.contact_sheet:
        selected = PINS
        if args.slugs:
            by_slug = {pin["slug"]: pin for pin in PINS}
            selected = []
            for slug in args.slugs:
                if slug not in by_slug:
                    die(f"unknown pin slug: {slug}")
                selected.append(by_slug[slug])
        contact_sheet(images, args.contact_sheet, selected)


if __name__ == "__main__":
    main()
