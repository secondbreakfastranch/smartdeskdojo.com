#!/usr/bin/env python3
"""Guard article heroes, cards, and off-site image hosts.

Fails when:
  (a) a built page's <img>, og:image, twitter:image, or JSON-LD image points
      at an external image host (amazon.com / media-amazon.com are allowed)
  (b) two articles with different slugs use the same hero file, unless that
      pair is listed in scripts/hero-allowlist.txt
  (c) a card linking to /articles/X.html uses an image other than X's hero
  (d) the same image file appears more than once as a qp-thumb or as a
      product/pick card image on one page
  (e) a qp-thumb has a missing or empty alt

Usage:
  python3 scripts/check-images.py
  python3 scripts/check-images.py --site _site
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST = Path(__file__).resolve().parent / "hero-allowlist.txt"

SITE_HOSTS = {"smartdeskdojo.com", "www.smartdeskdojo.com"}
AMAZON_SUFFIXES = (
    "amazon.com",
    "media-amazon.com",
    "ssl-images-amazon.com",
    "images-amazon.com",
)

ARTICLE_HREF = re.compile(r"^/articles/([^/]+)\.html$")
IMG_SRC = re.compile(r"""<img\b[^>]*?\ssrc=["']([^"']+)["']""", re.I)
META_TAG = re.compile(r"<meta\b[^>]*>", re.I)
META_PROP = re.compile(r"""\b(?:property|name)=["']([^"']+)["']""", re.I)
META_CONTENT = re.compile(r"""\bcontent=["']([^"']+)["']""", re.I)
LD_JSON = re.compile(
    r"""<script\b[^>]*type=["']application/ld\+json["'][^>]*>(.*?)</script>""",
    re.I | re.S,
)
HERO_BLOCK = re.compile(r'<div class="hero">(.*?)</div>', re.I | re.S)


def load_allowlist() -> list[set[str]]:
    groups: list[set[str]] = []
    if not ALLOWLIST.exists():
        return groups
    for raw in ALLOWLIST.read_text().splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        slugs = set(line.split())
        if len(slugs) >= 2:
            groups.append(slugs)
    return groups


def allowed_share(a: str, b: str, groups: list[set[str]]) -> bool:
    pair = {a, b}
    return any(pair <= group for group in groups)


def host_allowed(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return True
    host = (parsed.hostname or "").lower()
    if host in SITE_HOSTS:
        return True
    return any(host == suffix or host.endswith("." + suffix) for suffix in AMAZON_SUFFIXES)


def local_name(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path or url
    return Path(path).name


class ImageCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.images: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "img":
            return
        attr = {k.lower(): (v or "") for k, v in attrs}
        src = attr.get("src", "").strip()
        if src:
            self.images.append(src)


def jsonld_images(payload: object) -> list[str]:
    found: list[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            if "image" in node:
                found.extend(flatten_image(node["image"]))
            for key, value in node.items():
                if key != "image":
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(payload)
    return found


def flatten_image(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        urls = []
        for key in ("url", "contentUrl"):
            if isinstance(value.get(key), str):
                urls.append(value[key])
        return urls
    if isinstance(value, list):
        out: list[str] = []
        for item in value:
            out.extend(flatten_image(item))
        return out
    return []


def page_image_urls(html: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    collector = ImageCollector()
    try:
        collector.feed(html)
    except Exception:
        collector.images = IMG_SRC.findall(html)
    for src in collector.images:
        found.append(("img", src))

    for tag in META_TAG.findall(html):
        prop_m = META_PROP.search(tag)
        content_m = META_CONTENT.search(tag)
        if not prop_m or not content_m:
            continue
        prop = prop_m.group(1).lower()
        if prop in {"og:image", "og:image:url", "twitter:image", "twitter:image:src"}:
            found.append((prop, content_m.group(1).strip()))

    for block in LD_JSON.findall(html):
        text = block.strip()
        if not text:
            continue
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            continue
        for url in jsonld_images(data):
            found.append(("json-ld image", url))
    return found


def article_heroes(site: Path) -> dict[str, str]:
    heroes: dict[str, str] = {}
    articles = site / "articles"
    if not articles.is_dir():
        return heroes
    for path in sorted(articles.glob("*.html")):
        html = path.read_text(errors="ignore")
        block = HERO_BLOCK.search(html)
        src = None
        if block:
            img = IMG_SRC.search(block.group(1))
            if img:
                src = img.group(1)
        if not src:
            for kind, url in page_image_urls(html):
                if kind == "og:image":
                    src = url
                    break
        if src:
            heroes[path.stem] = src
    return heroes


def iter_cards(html: str) -> list[tuple[str, str]]:
    cards: list[tuple[str, str]] = []

    for match in re.finditer(
        r'<a\b[^>]*href="(/articles/[^"]+\.html)"[^>]*>(.*?)</a>',
        html,
        re.I | re.S,
    ):
        href, inner = match.group(1), match.group(2)
        img = IMG_SRC.search(inner)
        if img:
            cards.append((href, img.group(1)))

    for match in re.finditer(
        r'<div class="featured-card">(.*?)</div>\s*</div>',
        html,
        re.I | re.S,
    ):
        block = match.group(1)
        href_m = re.search(r'href="(/articles/[^"]+\.html)"', block)
        img = IMG_SRC.search(block)
        if href_m and img:
            cards.append((href_m.group(1), img.group(1)))
    return cards


PICK_CARD_CLASS = re.compile(
    r"\b(?:qp-card|qp-row|hw-card|pick-card|product-card)\b",
    re.I,
)
IMG_TAG = re.compile(r"<img\b[^>]*>", re.I)
IMG_CLASS = re.compile(r"""\bclass=["']([^"']*)["']""", re.I)
IMG_ALT = re.compile(r"""\balt=["']([^"']*)["']""", re.I)
IMG_SRC_ATTR = re.compile(r"""\bsrc=["']([^"']+)["']""", re.I)


class PickCardImageCollector(HTMLParser):
    """Collect qp-thumb images and images inside product/pick cards."""

    def __init__(self) -> None:
        super().__init__()
        self.thumbs: list[tuple[str, str | None]] = []
        self.card_images: list[str] = []
        self._card_depth = 0
        self._stack: list[bool] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = {k.lower(): (v or "") for k, v in attrs}
        classes = attr.get("class", "")
        is_card = bool(PICK_CARD_CLASS.search(classes))
        void = tag.lower() in {
            "area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr",
        }
        if not void:
            self._stack.append(is_card)
            if is_card:
                self._card_depth += 1
        if tag.lower() != "img":
            return
        src = attr.get("src", "").strip()
        alt = attr.get("alt")
        class_attr = classes
        if re.search(r"\bqp-thumb\b", class_attr, re.I):
            self.thumbs.append((src, alt))
        if src and (self._card_depth > 0 or re.search(r"\bqp-thumb\b", class_attr, re.I)):
            self.card_images.append(src)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {
            "area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr",
        }:
            return
        if not self._stack:
            return
        was_card = self._stack.pop()
        if was_card and self._card_depth:
            self._card_depth -= 1


def pick_card_problems(html: str) -> list[str]:
    collector = PickCardImageCollector()
    try:
        collector.feed(html)
    except Exception:
        collector = PickCardImageCollector()
        for tag in IMG_TAG.findall(html):
            class_m = IMG_CLASS.search(tag)
            classes = class_m.group(1) if class_m else ""
            src_m = IMG_SRC_ATTR.search(tag)
            src = src_m.group(1).strip() if src_m else ""
            alt_m = IMG_ALT.search(tag)
            alt = alt_m.group(1) if alt_m else None
            if re.search(r"\bqp-thumb\b", classes, re.I):
                collector.thumbs.append((src, alt))
                if src:
                    collector.card_images.append(src)

    problems: list[str] = []
    for src, alt in collector.thumbs:
        if alt is None or not alt.strip():
            label = src or "(missing src)"
            problems.append(f"qp-thumb has empty alt: {label}")

    counts: dict[str, int] = {}
    for src in collector.card_images:
        counts[local_name(src)] = counts.get(local_name(src), 0) + 1
    for filename, count in sorted(counts.items()):
        if count > 1:
            problems.append(
                f"image file {filename} appears {count} times as a qp-thumb or pick card image"
            )
    return problems


def html_pages(site: Path) -> list[Path]:
    pages = []
    for path in site.rglob("*.html"):
        rel = path.relative_to(site)
        if rel.parts and rel.parts[0] in {".git", "node_modules"}:
            continue
        pages.append(path)
    return sorted(pages)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default=str(ROOT / "_site"))
    args = parser.parse_args()
    site = Path(args.site)
    if not site.is_dir():
        print(f"Built site not found: {site}", file=sys.stderr)
        print("Run jekyll build first, or pass --site.", file=sys.stderr)
        return 2

    errors: list[str] = []
    groups = load_allowlist()
    heroes = article_heroes(site)

    # (a) external image hosts
    for page in html_pages(site):
        html = page.read_text(errors="ignore")
        rel = page.relative_to(site)
        for kind, url in page_image_urls(html):
            if not host_allowed(url):
                errors.append(f"{rel}: {kind} uses external host: {url}")

    # (b) duplicate heroes
    by_file: dict[str, list[str]] = {}
    for slug, src in heroes.items():
        by_file.setdefault(local_name(src), []).append(slug)
    for filename, slugs in sorted(by_file.items()):
        unique = sorted(set(slugs))
        if len(unique) < 2:
            continue
        for i, a in enumerate(unique):
            for b in unique[i + 1 :]:
                if not allowed_share(a, b, groups):
                    errors.append(
                        f"articles {a} and {b} share hero file {filename}"
                    )

    # (c) cards must use the linked article's hero
    for page in html_pages(site):
        html = page.read_text(errors="ignore")
        rel = page.relative_to(site)
        for href, src in iter_cards(html):
            m = ARTICLE_HREF.match(href)
            if not m:
                continue
            slug = m.group(1)
            expected = heroes.get(slug)
            if not expected:
                errors.append(f"{rel}: card links to {href} but that article has no hero")
                continue
            if local_name(src) != local_name(expected):
                errors.append(
                    f"{rel}: card for {href} uses {src}, expected {expected}"
                )

    # (d)(e) repeated pick-card images and empty qp-thumb alt
    for page in html_pages(site):
        html = page.read_text(errors="ignore")
        rel = page.relative_to(site)
        for problem in pick_card_problems(html):
            errors.append(f"{rel}: {problem}")

    if errors:
        print(f"check-images: {len(errors)} problem(s)")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"check-images: ok ({len(html_pages(site))} pages, "
        f"{len(heroes)} article heroes, {len(groups)} allowlist group(s))"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
