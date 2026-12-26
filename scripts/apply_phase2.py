#!/usr/bin/env python3
"""Apply Option B Phase 2 markup: picture/srcset, hub cards, related reading."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "images" / "r" / "manifest.json").read_text())
FALLBACK = "/standing-desk-hero.jpg"

CATS = [
    ("desks-chairs", "Desks & Chairs"),
    ("monitors-lighting", "Monitors & Lighting"),
    ("keyboards-mice", "Keyboards & Mice"),
    ("audio-mics", "Audio & Mics"),
    ("docks-accessories", "Docks & Accessories"),
    ("comparisons", "Comparisons"),
]


def local_name(src: str) -> str | None:
    if not src.startswith("/"):
        return None
    name = src.lstrip("/")
    if name in MANIFEST:
        return name
    return None


def srcset_for(name: str) -> str:
    entry = MANIFEST[name]
    parts = []
    seen = set()
    for key in ("480", "960", "full"):
        variant = entry["variants"][key]
        w = variant["width"]
        if w in seen:
            continue
        seen.add(w)
        parts.append(f"{variant['path']} {w}w")
    return ", ".join(parts)


def picture_tag(
    src: str,
    alt: str,
    *,
    sizes: str,
    lazy: bool = True,
    fetchpriority: str | None = None,
    width: str | None = None,
    height: str | None = None,
    extra_img: str = "",
) -> str:
    alt_esc = html.escape(alt, quote=True)
    attrs = [f'src="{html.escape(src, quote=True)}"', f'alt="{alt_esc}"']
    if width:
        attrs.append(f'width="{width}"')
    if height:
        attrs.append(f'height="{height}"')
    if lazy:
        attrs.append('loading="lazy"')
    if fetchpriority:
        attrs.append(f'fetchpriority="{fetchpriority}"')
    attrs.append(
        "onerror=\"this.onerror=null;this.removeAttribute('srcset');this.src='%s'\"" % FALLBACK
    )
    if extra_img:
        attrs.append(extra_img)
    img = "<img " + " ".join(attrs) + ">"
    name = local_name(src)
    if not name:
        return img
    source = (
        f'<source type="image/webp" srcset="{srcset_for(name)}" sizes="{sizes}">'
    )
    return f"<picture>{source}{img}</picture>"


def article_heroes() -> dict[str, str]:
    mapping = {
        "/setup-report.html": "/setup-report-hero.jpg",
        "/calculator.html": "/standing-desk-hero.jpg",
        "/reviews.html": "/standing-desk-hero.jpg",
        "/guides.html": "/standing-desk-hero.jpg",
    }
    hero_re = re.compile(
        r'<div class="hero">\s*<img src="([^"]+)"',
        re.S,
    )
    for path in (ROOT / "articles").glob("*.html"):
        text = path.read_text()
        m = hero_re.search(text)
        if m:
            mapping["/articles/" + path.name] = m.group(1)
    return mapping


HEROES = None


def classify(title: str, href: str, old_cat: str = "") -> str:
    blob = f"{title} {href} {old_cat}".lower()
    if " vs " in blob or "versus" in blob:
        return "comparisons"
    if any(k in blob for k in ("headphone", "mic", "speaker", "audio", "anc ")):
        return "audio-mics"
    if any(k in blob for k in ("dock", "thunderbolt", "usb-c dock", "connectivity")):
        return "docks-accessories"
    if any(
        k in blob
        for k in (
            "keyboard",
            "mouse",
            "mice",
            "macropad",
            "stream deck",
            "desk mat",
            "mousepad",
            "keyboard tray",
            "hall effect",
        )
    ):
        return "keyboards-mice"
    if any(
        k in blob
        for k in (
            "monitor",
            "light bar",
            "lamp",
            "webcam",
            "lighting",
            "screen extender",
            "ultrawide",
            "arm",
        )
    ):
        return "monitors-lighting"
    if any(k in blob for k in ("pc mount", "cable", "power", "accessor")):
        return "docks-accessories"
    return "desks-chairs"


def parse_hub_cards(text: str, card_class: str) -> list[dict]:
    cards = []
    current_cat = ""
    pattern = re.compile(
        rf'<h2 class="cat-header">(.*?)</h2>|<div class="{card_class}">(.*?)</div>\s*</div>',
        re.S,
    )
    # Simpler scan
    pos = 0
    cat_re = re.compile(r'<h2 class="cat-header">(.*?)</h2>')
    card_re = re.compile(
        rf'<div class="{card_class}">\s*<img src="([^"]+)" alt="([^"]*)"[^>]*>\s*<div>\s*<h3><a href="([^"]+)">(.*?)</a></h3>\s*<p>(.*?)</p>\s*</div>\s*</div>',
        re.S,
    )
    tokens = []
    for m in cat_re.finditer(text):
        tokens.append((m.start(), "cat", m.group(1)))
    for m in card_re.finditer(text):
        tokens.append((m.start(), "card", m))
    tokens.sort(key=lambda x: x[0])
    for _, kind, payload in tokens:
        if kind == "cat":
            current_cat = payload
        else:
            m = payload
            title = re.sub("<[^>]+>", "", m.group(4))
            cards.append(
                {
                    "src": m.group(1),
                    "alt": html.unescape(m.group(2)),
                    "href": m.group(3),
                    "title": html.unescape(title),
                    "desc": m.group(5).strip(),
                    "old_cat": current_cat,
                    "cat": classify(title, m.group(3), current_cat),
                }
            )
    return cards


def hub_card_html(card: dict) -> str:
    pic = picture_tag(
        card["src"],
        card["alt"] or card["title"],
        sizes="(max-width: 680px) 100vw, (max-width: 980px) 50vw, 33vw",
        lazy=True,
        extra_img='class="hub-thumb"',
    )
    kicker = dict(CATS)[card["cat"]]
    return f"""            <a class="hub-card" href="{card['href']}">
                <span class="hub-card-media">{pic}</span>
                <span class="hub-card-body">
                    <span class="card-kicker">{html.escape(kicker)}</span>
                    <h3>{html.escape(card['title'])}</h3>
                    <p>{card['desc']}</p>
                </span>
            </a>"""


def rebuild_hub(path: Path, card_class: str, heading: str, lead: str) -> None:
    text = path.read_text()
    cards = parse_hub_cards(text, card_class)
    if not cards:
        raise SystemExit(f"No cards parsed from {path}")
    grouped = {key: [] for key, _ in CATS}
    for card in cards:
        grouped[card["cat"]].append(card)

    sections = []
    for key, label in CATS:
        items = grouped[key]
        if not items:
            continue
        body = "\n".join(hub_card_html(c) for c in items)
        sections.append(
            f'        <section class="hub-section" id="{key}">\n'
            f'            <h2 class="cat-header">{html.escape(label)}</h2>\n'
            f'            <div class="hub-grid">\n{body}\n            </div>\n'
            f"        </section>"
        )

    # Replace inline style block with a short leftover if needed
    text = re.sub(r"    <style>.*?</style>\n", "", text, count=1, flags=re.S)
    text = text.replace("<body>", '<body class="editorial-page">')
    text = text.replace(
        '{% include site-header.html %}',
        '{% include site-header.html %}\n    {% include category-nav.html %}',
    )
    main_re = re.compile(
        r'<main id="main-content" class="site-main">.*?</main>',
        re.S,
    )
    new_main = (
        '<main id="main-content" class="site-main editorial-main">\n'
        f"        <h1>{heading}</h1>\n"
        f'        <p class="hub-lead">{lead}</p>\n'
        + "\n".join(sections)
        + "\n    </main>"
    )
    text, n = main_re.subn(new_main, text, count=1)
    if n != 1:
        raise SystemExit(f"Could not replace main in {path}")
    path.write_text(text)
    print(f"{path.name}: {len(cards)} cards")


def related_card(href: str, title: str) -> str:
    src = HEROES.get(href, FALLBACK)
    pic = picture_tag(
        src,
        title,
        sizes="(max-width: 800px) 100vw, (max-width: 1100px) 50vw, 33vw",
        lazy=True,
    )
    return (
        f'                <a class="related-card" href="{href}">\n'
        f'                    <span class="related-card-media">{pic}</span>\n'
        f"                    <h3>{title}</h3>\n"
        f"                </a>"
    )


def transform_related(text: str) -> str:
    def repl(match: re.Match) -> str:
        block = match.group(0)
        links = re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not links:
            return block
        cards = "\n".join(related_card(href, title.strip()) for href, title in links)
        return (
            '        <section class="related-reading">\n'
            "            <h2>Related reading</h2>\n"
            '            <div class="related-grid">\n'
            f"{cards}\n"
            "            </div>\n"
            "        </section>"
        )

    return re.sub(
        r'<section class="related-reading".*?</section>',
        repl,
        text,
        flags=re.S,
    )


HERO_IMG_RE = re.compile(
    r'(<div class="hero">)\s*<img src="([^"]+)" alt="([^"]*)"([^>]*)>',
    re.S,
)


def transform_hero(text: str) -> str:
    def repl(match: re.Match) -> str:
        src, alt, rest = match.group(2), html.unescape(match.group(3)), match.group(4)
        width = re.search(r'width="([^"]+)"', rest)
        height = re.search(r'height="([^"]+)"', rest)
        extra = ""
        style = re.search(r'style="([^"]*)"', rest)
        if style:
            extra = f'style="{style.group(1)}"'
        pic = picture_tag(
            src,
            alt,
            sizes="100vw",
            lazy=False,
            fetchpriority="high",
            width=width.group(1) if width else None,
            height=height.group(1) if height else None,
            extra_img=extra,
        )
        return f"{match.group(1)}{pic}"

    return HERO_IMG_RE.sub(repl, text)


def transform_articles() -> None:
    count = 0
    for path in sorted((ROOT / "articles").glob("*.html")):
        original = path.read_text()
        text = transform_hero(original)
        text = transform_related(text)
        if text != original:
            path.write_text(text)
            count += 1
    print(f"updated {count} articles")


def homepage_picture_from_bg(style: str, alt: str) -> str:
    m = re.search(r"url\('([^']+)'\)", style)
    src = m.group(1) if m else FALLBACK
    extra = ""
    pos = re.search(r"background-position:\s*([^;]+);", style)
    if pos:
        extra = f'style="object-position: {pos.group(1).strip()}"'
    return picture_tag(
        src,
        alt,
        sizes="(max-width: 680px) 100vw, (max-width: 980px) 50vw, 33vw",
        lazy=True,
        extra_img=extra,
    )


def transform_homepage() -> None:
    path = ROOT / "index.html"
    text = path.read_text()
    text = re.sub(r"    <style>.*?</style>\n", "", text, count=1, flags=re.S)
    text = text.replace("<body>", '<body class="editorial-page">')
    text = text.replace(
        "{% include site-header.html %}",
        "{% include site-header.html %}\n    {% include category-nav.html %}",
    )
    text = text.replace(
        '<main id="main-content" class="site-main">',
        '<main id="main-content" class="site-main editorial-main">',
    )
    text = text.replace(
        '<h1 class="hero-title">SMARTDESK<span style="color: var(--text);">DOJO</span></h1>',
        '<h1 class="hero-title">SMARTDESK<span class="hero-title-rest">DOJO</span></h1>',
    )

    # Home office pick image
    text = re.sub(
        r'(<a class="sale-weekend-media" href="/articles/best-monitor-light-bars-2026.html">)\s*<img src="/monitor-light-bar-hero.webp"[^>]*>',
        lambda m: m.group(1)
        + picture_tag(
            "/monitor-light-bar-hero.webp",
            "Dual-monitor desk with a laptop, keyboard, and boom microphone",
            sizes="(max-width: 980px) 100vw, 50vw",
            lazy=False,
            width="1600",
            height="900",
        ),
        text,
        count=1,
    )
    text = text.replace(
        '<span class="featured-badge">Home office pick</span>',
        '<span class="featured-badge home-pick">Home office pick</span>',
    )

    def feat_img(match: re.Match) -> str:
        style = match.group(1)
        # alt from following heading if possible
        return f'<div class="card-media">{homepage_picture_from_bg(style, "Guide thumbnail")}</div>'

    text = re.sub(
        r'<div class="featured-img" style="([^"]*)"></div>',
        feat_img,
        text,
    )

    def card_img(match: re.Match) -> str:
        style = match.group(1)
        return f'<div class="card-media">{homepage_picture_from_bg(style, "Guide thumbnail")}</div>'

    text = re.sub(
        r'<div class="card-img" style="([^"]*)"></div>',
        card_img,
        text,
    )
    text = text.replace('<div class="card-content">', '<div class="card-body">')

    # Group latest intel cards into category sections while keeping the filter grid id.
    grid_match = re.search(
        r'<div class="grid" id="intel-grid">(.*?)</div>\s*<p id="intel-empty"',
        text,
        re.S,
    )
    if not grid_match:
        raise SystemExit("Could not find intel grid")
    cards = re.findall(
        r'<a href="([^"]+)" class="card" data-category="([^"]+)">(.*?)</a>',
        grid_match.group(1),
        re.S,
    )
    grouped = {key: [] for key, _ in CATS}
    for href, old_cat, inner in cards:
        title_m = re.search(r"<h3>(.*?)</h3>", inner, re.S)
        title = re.sub("<[^>]+>", "", title_m.group(1) if title_m else href)
        cat = classify(title, href, old_cat)
        grouped[cat].append(
            f'            <a href="{href}" class="card" data-category="{old_cat}" data-hub="{cat}">{inner}</a>'
        )

    sections = ['        <div id="intel-grid">']
    for key, label in CATS:
        items = grouped[key]
        if not items:
            continue
        sections.append(f'        <section class="intel-section" id="{key}">')
        sections.append(f'            <h2 class="cat-header">{html.escape(label)}</h2>')
        sections.append('            <div class="card-grid">')
        sections.extend(items)
        sections.append("            </div>")
        sections.append("        </section>")
    sections.append("        </div>")
    text = text[: grid_match.start()] + "\n".join(sections) + "\n\n        <p id=\"intel-empty\"" + text[grid_match.end() :]

    # Convert leftover inline signup styles by adding a class; keep the form.
    text = text.replace(
        '<div style="max-width: 600px; margin: 60px auto; background: rgba(0, 242, 254, 0.03); border: 1px solid rgba(0, 242, 254, 0.2); border-radius: 12px; padding: 40px; text-align: center;">',
        '<div class="home-signup">',
    )
    text = text.replace(
        '<div class="seva-fields formkit-fields" style="display: flex; gap: 10px; justify-content: center; flex-wrap: wrap;">',
        '<div class="seva-fields formkit-fields home-signup-fields">',
    )

    # Filter JS: hide empty sections too
    old_js = """            cards.forEach(function (card) {
                var ok = cat === 'all' || card.getAttribute('data-category') === cat;
                card.classList.toggle('is-hidden', !ok);
                if (ok) shown += 1;
            });
            if (empty) empty.hidden = shown !== 0;"""
    new_js = """            cards.forEach(function (card) {
                var ok = cat === 'all' || card.getAttribute('data-category') === cat;
                card.classList.toggle('is-hidden', !ok);
                if (ok) shown += 1;
            });
            grid.querySelectorAll('.intel-section').forEach(function (section) {
                var visible = section.querySelectorAll('.card:not(.is-hidden)').length;
                section.classList.toggle('is-empty', visible === 0);
            });
            if (empty) empty.hidden = shown !== 0;"""
    if old_js not in text:
        raise SystemExit("Homepage filter JS snippet not found")
    text = text.replace(old_js, new_js)
    path.write_text(text)
    print(f"index.html: {len(cards)} intel cards")


def main() -> None:
    global HEROES
    HEROES = article_heroes()
    rebuild_hub(
        ROOT / "reviews.html",
        "review-card",
        "Battlestation gear reviews",
        "Research-based guides to the hardware behind a work-from-home setup. Each guide compares published specs, manufacturer data, and owner reports.",
    )
    rebuild_hub(
        ROOT / "guides.html",
        "guide-card",
        "Battlestation setup guides",
        "From ergonomic calibration to cable management, these guides walk you through building a battlestation that works as hard as you do. Start with the calculator to dial in your numbers, then work through each guide for a complete setup.",
    )
    transform_articles()
    transform_homepage()


if __name__ == "__main__":
    main()
