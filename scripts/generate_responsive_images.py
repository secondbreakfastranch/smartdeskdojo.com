#!/usr/bin/env python3
"""Generate 480w / 960w / full WebP variants for local hero images.

Original .jpg / .png / .webp files stay in place so Open Graph, Twitter,
Pinterest feeds, and external backlinks keep working.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "r"
SKIP_NAMES = {
    "logo.png",
    "favicon-32.png",
    "apple-touch-icon.png",
    "logo-nav.webp",
}
WIDTHS = (480, 960)


def sources() -> list[Path]:
    files = []
    for path in sorted(ROOT.iterdir()):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        if path.name in SKIP_NAMES:
            continue
        files.append(path)
    return files


def save_webp(im: Image.Image, dest: Path, width: int | None) -> tuple[int, int]:
    frame = im.convert("RGB")
    if width and frame.width > width:
        height = max(1, round(frame.height * (width / frame.width)))
        frame = frame.resize((width, height), Image.Resampling.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    frame.save(dest, "WEBP", quality=78, method=6)
    return frame.width, frame.height


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    original_bytes = 0
    variant_bytes = 0
    for src in sources():
        original_bytes += src.stat().st_size
        with Image.open(src) as im:
            im.load()
            stem = src.stem
            entry = {"src": f"/{src.name}", "width": im.width, "height": im.height, "variants": {}}
            for width in WIDTHS:
                dest = OUT / f"{stem}-{width}.webp"
                w, h = save_webp(im, dest, width)
                entry["variants"][str(width)] = {
                    "path": f"/images/r/{dest.name}",
                    "width": w,
                    "height": h,
                    "bytes": dest.stat().st_size,
                }
                variant_bytes += dest.stat().st_size
            full = OUT / f"{stem}.webp"
            w, h = save_webp(im, full, None)
            entry["variants"]["full"] = {
                "path": f"/images/r/{full.name}",
                "width": w,
                "height": h,
                "bytes": full.stat().st_size,
            }
            variant_bytes += full.stat().st_size
            manifest[src.name] = entry
            print(f"{src.name}: {im.width}x{im.height} -> 480/960/full webp")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"originals {original_bytes} bytes; generated variants {variant_bytes} bytes")


if __name__ == "__main__":
    main()
