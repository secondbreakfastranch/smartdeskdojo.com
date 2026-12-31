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
from email.utils import parsedate_to_datetime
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

# Extra claims that are fine to leave in older feed copy ("noise ratings")
# but are not allowed on new spec pins.
SPEC_BANNED = ("our pick", "stars", "rating")

# Explicit breaks reconstruct the pin title exactly when joined with spaces.
# Widths were measured against Montserrat 900 at TITLE_SIZE.
# Later weekly batches added pins that were published in the feeds before
# those definitions were copied back into this list. Keep every published
# slug here so regenerating feeds cannot drop an existing item.
PINS = [
    {
        "slug": "pin-desk-organizers-home-office-2027",
        "article": "articles/best-desk-organizers-home-office-2027.html",
        "image": "best-desk-organizers-home-office-2027-hero.jpg",
        "centering": (0.50, 0.48),
        "photo_h": 700,
        "layout": "ink",
        "accent": "cyan",
        "eyebrow": "CLEAN DESK",
        "title": "Zone the Desk, Then Buy",
        "lines": ["Zone the Desk,", "Then Buy"],
        "bullets": [
            "Riser with a drawer and pen holders",
            "Stick-on drawers under the desktop",
            "Cable box sized to the power strip",
            "Pegboard is an optional upgrade",
        ],
        "description": (
            "A clean home office starts by zone: a monitor riser with a drawer, stick-on "
            "under-desk drawers, a cable box for the power strip, and drawer trays. "
            "The VIVO clamp-on pegboard is an optional upgrade listed for 66 pounds."
        ),
        "pub": "Tue, 12 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-desk-organizers-home-office-2027-20261231",
    },
    {
        "slug": "pin-monitor-light-bars-bias-lighting-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "image": "monitor-light-bar-hero.webp",
        "centering": (0.62, 0.42),
        "photo_h": 760,
        "layout": "ink",
        "accent": "cyan",
        "eyebrow": "BIAS LIGHTING",
        "title": "Bias Lighting: Worth It?",
        "lines": ["Bias Lighting:", "Worth It?"],
        "bullets": [
            "Asymmetric light, not a desk lamp",
            "Halo 2 adds a rear backlight",
            "Quntis Pro: front light only",
            "Halo 2 spans 2700K to 6500K",
        ],
        "description": (
            "A monitor light bar throws asymmetric light onto the desk, which a desk lamp "
            "does not. The BenQ ScreenBar Halo 2 adds a rear backlight for the wall, while "
            "the Quntis ScreenLinear Pro is front light only."
        ),
        "pub": "Tue, 29 Dec 2026 17:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-bias-lighting-2026-20261229",
    },
    {
        "slug": "pin-laptop-screen-extenders-macbook-ports-2026",
        "article": "articles/laptop-screen-extenders-2026.html",
        "image": "screen-extender-hero.jpg",
        "centering": (0.18, 0.55),
        "photo_h": 600,
        "layout": "rail",
        "accent": "blue",
        "eyebrow": "MACBOOK PORTS",
        "title": "MacBook Ports for Extenders",
        "lines": ["MacBook Ports", "for Extenders"],
        "bullets": [
            "Most listings include Mac support",
            "M1/M2 Air: two USB-C ports",
            "Charge plus extender needs a hub",
            "14.2-inch dual: Windows only",
        ],
        "description": (
            "Most laptop screen extenders on this page list Mac support, including the "
            "Hyangin Triple and the Cybotioe One-Cable. M1 and M2 MacBook Air models with "
            "two USB-C ports need a powered hub to charge, and the 14.2-inch dual is Windows only."
        ),
        "pub": "Wed, 30 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-laptop-screen-extenders-macbook-ports-2026-20261229",
    },
    {
        "slug": "pin-hall-effect-work-gaming-actuation-2026",
        "article": "articles/hall-effect-keyboards-productivity-2026.html",
        "image": "hall-effect-keyboard-hero.webp",
        "centering": (0.55, 0.42),
        "photo_h": 700,
        "layout": "band",
        "accent": "cyan",
        "eyebrow": "WORK AND GAMING",
        "title": "One Board for Work and Play",
        "lines": ["One Board for", "Work and Play"],
        "bullets": [
            "Actuation from 0.1 to 4.0 mm",
            "Tune keys for coding or games",
            "Wooting 60HE+: gaming plus work",
            "Rapid trigger resets on lift",
        ],
        "description": (
            "Hall effect boards on this page list adjustable actuation, including 0.1 mm to "
            "4.0 mm on the Wooting 60HE+. The decision matrix lists that board for gaming plus "
            "productivity, with rapid trigger that resets as the finger lifts."
        ),
        "pub": "Thu, 31 Dec 2026 17:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-hall-effect-work-gaming-actuation-2026-20261229",
    },
    {
        "slug": "pin-standing-desk-height-range-2026",
        "article": "articles/standing-desk-revolution-2026.html",
        "image": "standing-desk-person.jpg",
        "centering": (0.38, 0.28),
        "photo_h": 800,
        "layout": "rail",
        "accent": "cyan",
        "eyebrow": "HEIGHT RANGE",
        "title": "Tall or Short? Check Height",
        "lines": ["Tall or Short?", "Check Height"],
        "bullets": [
            "V3 standing height: 46.5 in",
            "Duo dual-stage: 47.7 in",
            "Duo suits users up to 6 ft",
            "Over 5 ft 8 in looks down",
        ],
        "description": (
            "This page lists a 46.5-inch Uplift V3 standing height. The Branch Duo dual-stage "
            "frame rises to 47.7 inches, enough for users up to 6 feet, while a single-stage "
            "frame leaves anyone over 5 feet 8 inches looking down at the screen."
        ),
        "pub": "Tue, 29 Dec 2026 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-standing-desk-height-range-2026-20261229",
    },
    {
        "slug": "pin-desk-mats-felt-leather-cloth-2026",
        "article": "articles/best-desk-mats-mousepads-2026.html",
        "image": "desk-mat-hero.webp",
        "centering": (0.78, 0.62),
        "photo_h": 840,
        "layout": "ink",
        "accent": "blue",
        "eyebrow": "FELT, LEATHER, CLOTH",
        "title": "Felt vs Leather vs Cloth",
        "lines": ["Felt vs Leather", "vs Cloth"],
        "bullets": [
            "Graf Lantz: merino wool felt",
            "Orbitkey: vegan leather, wipe-clean",
            "Cloth pads: speed-oriented glide",
            "FireBee: stitched-edge cloth",
        ],
        "description": (
            "This guide compares wool felt, vegan leather, and cloth desk mats. The Graf Lantz "
            "Mosen Large is 100 percent merino wool felt, the Orbitkey is the wipe-clean vegan "
            "leather pad, and micro-weave cloth pads such as the Corsair MM700 RGB are the "
            "speed-oriented surface."
        ),
        "pub": "Wed, 30 Dec 2026 17:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-desk-mats-felt-leather-cloth-2026-20261229",
    },
    {
        "slug": "pin-desk-shelves-width-load-2026",
        "article": "articles/best-desk-shelves-monitor-risers-2026.html",
        "image": "desk-shelf-hero.jpg",
        "centering": (0.35, 0.45),
        "photo_h": 600,
        "layout": "band",
        "accent": "blue",
        "eyebrow": "SHELF SPECS",
        "title": "Width, Clearance, and Load",
        "lines": ["Width, Clearance,", "and Load"],
        "bullets": [
            "Dual 24-inch screens: 42-44 in",
            "Aothia: 43 in, 50 lb, 5-6 in",
            "BoYata 36 in is short of that",
            "Samdi lists 22 lb on the table",
        ],
        "description": (
            "Side-by-side 24-inch displays occupy about 42 to 44 inches. The Aothia stand lists "
            "43 inches, 50 lb, and 5 to 6 inches of clearance. The 36-inch BoYata is short of "
            "that dual-24 span, and the Samdi table lists 22 lb."
        ),
        "pub": "Thu, 31 Dec 2026 16:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-desk-shelves-width-load-2026-20261229",
    },
    {
        "slug": "pin-benq-halo-2-vs-quntis-2026",
        "article": "articles/benq-screenbar-halo-2-vs-quntis-2026.html",
        "image": "benq-halo-2-vs-quntis-hero.jpg",
        "centering": (0.50, 0.42),
        "photo_h": 700,
        "layout": "rail",
        "accent": "cyan",
        "eyebrow": "HALO 2 VS QUNTIS",
        "title": "Halo 2 vs Quntis ScreenLinear",
        "lines": ["Halo 2 vs Quntis", "ScreenLinear"],
        "bullets": [
            "Halo 2: 50 cm, rear backlight",
            "Quntis Pro: 40 cm, 5W USB-C",
            "Halo 2 needs 5V/3A, up to 15W",
            "Quntis 24-27 in; Halo 2 27-34",
        ],
        "description": (
            "The BenQ ScreenBar Halo 2 is a 50 cm bar with a rear backlight and 5V/3A USB-C, "
            "up to 15W, for 27 to 34 inch screens. The Quntis ScreenLinear Pro is a 40 cm, 5W "
            "bar for 24 to 27 inch monitors, with no rear backlight."
        ),
        "pub": "Fri, 01 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-benq-halo-2-vs-quntis-2026-20261229",
    },
    {
        "slug": "pin-kvm-switches-laptop-gaming-2027",
        "article": "articles/best-kvm-switches-wfh-gaming-2027.html",
        "image": "best-kvm-switches-wfh-gaming-2027-hero.jpg",
        "centering": (0.48, 0.50),
        "photo_h": 700,
        "layout": "ink",
        "accent": "blue",
        "eyebrow": "TWO COMPUTERS",
        "title": "Work Laptop + Gaming PC",
        "lines": ["Work Laptop +", "Gaming PC"],
        "bullets": [
            "Share monitors, keyboard, mouse",
            "iDock C10: USB-C laptop, 60W",
            "TESmart DP 1.4: dual 4K 144Hz",
            "USB switch if screens have 2 inputs",
        ],
        "description": (
            "A KVM lets a work laptop and a gaming PC share the monitors, keyboard, and mouse. "
            "The iDock C10 lists 60W USB-C charging, the TESmart DisplayPort 1.4 KVM lists dual "
            "4K at 144Hz, and a USB-only switch fits monitors that already have two inputs."
        ),
        "pub": "Sat, 02 Jan 2027 17:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-kvm-switches-laptop-gaming-2027-20261229",
    },
    {
        "slug": "pin-under-desk-bike-vs-walking-pad-2026",
        "article": "articles/best-under-desk-exercise-equipment-2026.html",
        "image": "under-desk-exercise-hero.jpg",
        "centering": (0.55, 0.40),
        "photo_h": 600,
        "layout": "band",
        "accent": "cyan",
        "eyebrow": "ACTIVE WORKSTATION",
        "title": "Walking Pad or Under-Desk Bike?",
        "lines": ["Walking Pad or", "Under-Desk Bike?"],
        "bullets": [
            "Bikes: circular pedal motion",
            "Ellipticals: walking-like glide",
            "Units sit 8 to 10 inches tall",
            "Cubii Move lists 8.5 inches",
        ],
        "description": (
            "Walking pads are louder, larger, and more expensive. Under-desk bikes use a circular "
            "pedal motion, ellipticals use a walking-like glide, most units are 8 to 10 inches "
            "tall, and the Cubii Move lists 8.5 inches."
        ),
        "pub": "Fri, 01 Jan 2027 16:00:00 GMT",
        "feed": "walking",
        "guid": "smartdeskdojo-pin-under-desk-bike-vs-walking-pad-2026-20261229",
    },
    {
        "slug": "pin-seat-cushions-office-chair-2026",
        "article": "articles/best-seat-cushions-lumbar-support-2026.html",
        "image": "seat-cushion-hero.jpg",
        "centering": (0.78, 0.55),
        "photo_h": 600,
        "layout": "rail",
        "accent": "blue",
        "eyebrow": "CHAIR UPGRADE",
        "title": "Upgrade an Uncomfortable Chair",
        "lines": ["Upgrade an", "Uncomfortable Chair"],
        "bullets": [
            "Cushion Lab: 60 kg/m3 gel foam",
            "U-shaped cutout for the tailbone",
            "Everlasting: built-in lumbar strap",
            "Most cushions: 17 to 18 in wide",
        ],
        "description": (
            "A seat cushion can upgrade an uncomfortable office chair. Cushion Lab lists 60 kg/m3 "
            "gel memory foam and a U-shaped coccyx cutout, Everlasting Comfort includes a lumbar "
            "strap, and most cushions on this page are 17 to 18 inches wide."
        ),
        "pub": "Sun, 03 Jan 2027 17:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-seat-cushions-office-chair-2026-20261229",
    },
    {
        "slug": "pin-budget-hall-effect-keyboards-2026",
        "article": "articles/best-budget-hall-effect-keyboards-under-100-2026.html",
        "image": "budget-hall-effect-keyboards-hero.jpg",
        "centering": (0.5, 0.58),
        "photo_h": 740,
        "layout": "band",
        "accent": "cyan",
        "eyebrow": "UNDER $100",
        "title": "Hall Effect Under $100",
        "lines": ["Hall Effect", "Under $100"],
        "bullets": [
            "Magnetic switches under $100",
            "Rapid trigger on these boards",
            "8,000 Hz polling on most",
            "Layouts from 60% to 98 keys",
        ],
        "description": (
            "Hall effect keyboards under $100 on this page list magnetic switches and "
            "rapid trigger, and most list 8,000 Hz wired polling. Layouts run from a "
            "60 percent board to the 98-key Royal Kludge C98 HE."
        ),
        "pub": "Mon, 21 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-budget-hall-effect-keyboards-20261215",
    },
    {
        "slug": "pin-under-desk-heaters-2026",
        "article": "articles/best-under-desk-heaters-cold-home-office-2026.html",
        "image": "best-under-desk-heaters-hero.webp",
        "centering": (0.85, 0.62),
        "photo_h": 760,
        "layout": "rail",
        "accent": "blue",
        "eyebrow": "COLD OFFICE",
        "title": "Cold Office, Warm Feet",
        "lines": ["Cold Office,", "Warm Feet"],
        "bullets": [
            "Warm the person, not the room",
            "Desk panels list 105 to 235W",
            "500W ceramic: tip-over shutoff",
            "DREO lists tip-over and overheat",
        ],
        "description": (
            "A cold home office on this page is often cold feet, and the desk-shaped "
            "listings publish about 105 to 235 watts. The 500W ceramic listing includes "
            "tip-over shutoff, and the DREO 1500W listing includes tip-over and overheat protection."
        ),
        "pub": "Sun, 20 Dec 2026 16:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-under-desk-heaters-20261215",
    },
    {
        "slug": "pin-budget-standing-desk-who-for-2026",
        "article": "articles/best-budget-standing-desks-under-300-2026.html",
        "image": "budget-standing-desks-hero.jpg",
        "centering": (0.0, 0.5),
        "photo_h": 700,
        "layout": "band",
        "accent": "blue",
        "eyebrow": "UNDER $300",
        "title": "Standing Desk on a Budget?",
        "lines": ["Standing Desk", "on a Budget?"],
        "subtitle": "What under $300 gets you",
        "bullets": [
            "Most listings are single-motor",
            "Heights cluster near 28 to 47 in",
            "E6: dual motor, 23.6 to 48.8 in",
            "E6 lists a 220 lb capacity",
        ],
        "description": (
            "Under $300, most of these standing desks are single-motor frames with a "
            "listed height near 28 to 47 inches. The FlexiSpot E6 Essential is the "
            "confirmed dual-motor listing, at 23.6 to 48.8 inches and 220 lb."
        ),
        "pub": "Sat, 19 Dec 2026 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-budget-standing-desk-who-for-20261215",
    },
    {
        "slug": "pin-monitor-light-bars-checklist-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "image": "monitor-light-bar-hero.webp",
        "centering": (1.0, 0.5),
        "photo_h": 760,
        "layout": "rail",
        "accent": "blue",
        "eyebrow": "LIGHT BAR SPECS",
        "title": "Light Bar Spec Checklist",
        "lines": ["Light Bar", "Spec Checklist"],
        "bullets": [
            "1000R needs a foldable bar",
            "Auto-dimming or a motion sensor",
            "Ranges include 2700K to 6500K",
            "Puck, touch, or USB-C power",
        ],
        "description": (
            "Before buying, check curved-monitor fit, auto-dimming or a motion sensor, "
            "color temperature, the controller, and USB power. Published spans include "
            "2700K to 6500K, and a 1000R curve needs a foldable bar."
        ),
        "pub": "Fri, 18 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-checklist-20261215",
    },
    {
        "slug": "pin-hall-effect-vs-mechanical-2026",
        "article": "articles/hall-effect-keyboards-productivity-2026.html",
        "image": "hall-effect-keyboard-hero.webp",
        "centering": (0.5, 0.0),
        "photo_h": 560,
        "layout": "ink",
        "accent": "cyan",
        "eyebrow": "HALL VS MECHANICAL",
        "title": "Hall Effect vs Mechanical",
        "lines": ["Hall Effect vs", "Mechanical"],
        "bullets": [
            "Mechanical: two metal contacts",
            "Hall effect: magnet and sensor",
            "Actuation from 0.1 to 4.0 mm",
            "Rapid trigger resets on lift",
        ],
        "description": (
            "Mechanical switches close two metal contacts. Hall effect switches use a "
            "magnet and a sensor, with adjustable actuation from 0.1 mm to 4.0 mm and "
            "rapid trigger that resets as the finger lifts."
        ),
        "pub": "Thu, 17 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-hall-effect-vs-mechanical-20261215",
    },
    {
        "slug": "pin-desk-shelves-monitor-risers-2026",
        "article": "articles/best-desk-shelves-monitor-risers-2026.html",
        "image": "desk-shelf-hero.jpg",
        "centering": (1.0, 0.5),
        "photo_h": 600,
        "layout": "ink",
        "accent": "blue",
        "eyebrow": "EYE-LEVEL SCREEN",
        "title": "Raise the Monitor, Free the Desk",
        "lines": ["Raise the Monitor,", "Free the Desk"],
        "bullets": [
            "Screen to eye level, no clamp",
            "Risers lift about 4 to 6 inches",
            "Storage in the gap underneath",
            "Clearance runs 2.5 to 6 inches",
        ],
        "description": (
            "A monitor riser or desk shelf raises the screen to eye level and opens "
            "storage underneath, with no clamp and no drilling. Listed lift is about "
            "4 to 6 inches, and under-shelf clearance runs from 2.5 to 6 inches."
        ),
        "pub": "Wed, 16 Dec 2026 16:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-desk-shelves-monitor-risers-20261215",
    },
    {
        "slug": "pin-laptop-screen-extenders-travel-2026",
        "article": "articles/laptop-screen-extenders-2026.html",
        "image": "screen-extender-hero.jpg",
        "centering": (0.0, 0.5),
        "photo_h": 600,
        "layout": "rail",
        "accent": "cyan",
        "eyebrow": "TRAVEL SCREENS",
        "title": "Dual Screens Anywhere",
        "lines": ["Dual Screens", "Anywhere"],
        "bullets": [
            "Dual, triple, or quad panels",
            "Hyangin fits 13.3 to 17.3 in",
            "Midrange tier: WFH plus travel",
            "KYY X90G quad lists 4.8 lb",
        ],
        "description": (
            "Screen extenders give hybrid and traveling laptop workers dual, triple, "
            "or quad panels that clamp to the lid. The Hyangin triple lists a 13.3 to "
            "17.3 inch fit, and the KYY X90G quad lists 4.8 lb."
        ),
        "pub": "Wed, 16 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-laptop-screen-extenders-travel-20261215",
    },
    {
        "slug": "pin-standing-desk-buying-checklist-2026",
        "article": "articles/standing-desk-revolution-2026.html",
        "image": "standing-desk-hero.jpg",
        "centering": (0.5, 0.0),
        "photo_h": 760,
        "layout": "rail",
        "accent": "cyan",
        "eyebrow": "BUYING CHECKLIST",
        "title": "Standing Desk Buying Checklist",
        "lines": ["Standing Desk", "Buying Checklist"],
        "bullets": [
            "V3 standing height: 46.5 in",
            "E7 Pro and Duo: dual motors",
            "V3 355 lb, E7 355, Duo 275",
            "Cheaper desks wobble above 43 in",
        ],
        "description": (
            "Check height, motors, capacity, stability, and desktop size. This page "
            "lists a 46.5-inch V3 standing height, dual motors on the 48-inch E7 Pro "
            "and the 36-inch Duo, and lift figures of 355 lb for the V3 and E7 Pro, and 275 lb for the Duo."
        ),
        "pub": "Tue, 15 Dec 2026 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-standing-desk-buying-checklist-20261215",
    },
    {
        "slug": "pin-monitor-light-bars-glare-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "image": "monitor-light-bar-hero.webp",
        "centering": (0.0, 0.5),
        "photo_h": 700,
        "layout": "band",
        "accent": "cyan",
        "eyebrow": "GLARE AT NIGHT",
        "title": "Glare on Your Monitor at Night?",
        "lines": ["Glare on Your", "Monitor at Night?"],
        "bullets": [
            "Asymmetric light on the desk",
            "Screen stays glare-free",
            "Halo 2 backlight fills the wall",
            "A desk lamp cannot match it",
        ],
        "description": (
            "A monitor light bar casts asymmetric light onto the desk and leaves the "
            "screen glare-free, which a desk lamp does not. The BenQ Halo 2 adds a "
            "rear backlight for the wall behind the monitor and a motion sensor."
        ),
        "pub": "Tue, 15 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-glare-20261215",
    },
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
            "15.6-inch portable monitor, slim keyboard, and one 100W charger "
            "for a week away from your own desk."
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
            "with the size and thickness of each mat. Floortex, Amazon "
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
    {
        "slug": "pin-budget-standing-desk-l-shaped-2026",
        "article": "articles/best-budget-standing-desks-under-300-2026.html",
        "eyebrow": "CORNER DESK",
        "title": "Corner Desk for Two Screens?",
        "description": (
            "The SHW 55-inch L-shaped standing desk is the corner-top pick among standing desks under $300, with room for a multi-monitor layout. Its listed maximum height is 45 inches, and the listing does not state the motor count."
        ),
        "pub": "Sun, 10 Jan 2027 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-budget-standing-desk-l-shaped-2026-20261222",
    },
    {
        "slug": "pin-standing-desk-sit-stand-rhythm-2026",
        "article": "articles/standing-desk-revolution-2026.html",
        "eyebrow": "SIT-STAND RHYTHM",
        "title": "Sit 30 Minutes, Stand 45",
        "description": (
            "Ergonomics research cited on this page points to 30 minutes sitting and 45 minutes standing, rather than the 50/50 split most people assume. Memory presets on desks like the FlexiSpot E7 Pro switch between calibrated heights with one tap."
        ),
        "pub": "Wed, 06 Jan 2027 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-standing-desk-sit-stand-rhythm-2026-20261222",
    },
    {
        "slug": "pin-standing-desk-heavy-setup-2026",
        "article": "articles/standing-desk-revolution-2026.html",
        "eyebrow": "HEAVY BATTLESTATIONS",
        "title": "Built for a Heavy Setup",
        "description": (
            "The Uplift V3 lists a 355 lb lift capacity and a 15-year warranty, with an anti-collision sensor as standard. Its listed standing height is 46.5 inches, which suits heavy battlestations and dual ultrawide setups."
        ),
        "pub": "Fri, 01 Jan 2027 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-standing-desk-heavy-setup-2026-20261222",
    },
    {
        "slug": "pin-budget-standing-desk-small-space-2026",
        "article": "articles/best-budget-standing-desks-under-300-2026.html",
        "eyebrow": "SMALL ROOM",
        "title": "Standing Desk, Small Room",
        "description": (
            "The FlexiSpot EN1 40x24 is the small-space pick among standing desks under $300. It has a one-piece 40-inch top, a single motor, four memory presets, and a listed height range of 28.6 to 46.5 inches."
        ),
        "pub": "Mon, 28 Dec 2026 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-budget-standing-desk-small-space-2026-20261222",
    },
    {
        "slug": "pin-budget-standing-desk-motors-2026",
        "article": "articles/best-budget-standing-desks-under-300-2026.html",
        "eyebrow": "MOTOR COUNT",
        "title": "One Motor or Two?",
        "description": (
            "Most standing desks under $300 on this page use a single motor. The FlexiSpot E6 Essential is the dual-motor, 3-stage listing, with a 23.6 to 48.8 inch height range and a 220 lb listed capacity."
        ),
        "pub": "Thu, 24 Dec 2026 16:00:00 GMT",
        "feed": "standing",
        "guid": "smartdeskdojo-pin-budget-standing-desk-motors-2026-20261222",
    },
    {
        "slug": "pin-setup-report-share-2026",
        "article": "setup-report.html",
        "eyebrow": "SETUP REPORT",
        "title": "A Desk Setup Sized to You",
        "description": (
            "The personalized ergonomic setup report turns your height and weight into chair height, seated and standing desk heights, monitor distance, and cable slack. It also suggests hardware matched to your size, and a Copy link button lets you share the report."
        ),
        "pub": "Sat, 09 Jan 2027 16:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-setup-report-share-2026-20261222",
    },
    {
        "slug": "pin-setup-report-cable-slack-2026",
        "article": "setup-report.html",
        "eyebrow": "CABLE SLACK",
        "title": "How Much Cable Slack?",
        "description": (
            "The personalized setup report works out cable slack from your desk's seated-to-standing travel. It lists a minimum length for the power strip cord, monitor cables, PC power cord, and USB hub, and suggests mounting the power strip in a tray that rises with the desk."
        ),
        "pub": "Sun, 03 Jan 2027 16:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-setup-report-cable-slack-2026-20261222",
    },
    {
        "slug": "pin-setup-report-desk-height-2026",
        "article": "setup-report.html",
        "eyebrow": "DESK HEIGHT",
        "title": "Your Desk Height, From Your Height",
        "description": (
            "Enter your height and weight to get a personalized ergonomic setup report. It lists chair height, seated desk height, and standing desk height from your measurements, plus a 20 to 28 inch eye-to-screen monitor distance."
        ),
        "pub": "Wed, 30 Dec 2026 16:00:00 GMT",
        "feed": "ergonomic",
        "guid": "smartdeskdojo-pin-setup-report-desk-height-2026-20261222",
    },
    {
        "slug": "pin-interactive-smart-desk-room-2026",
        "article": "",
        "eyebrow": "SMART DESK ROOM",
        "title": "Explore the Interactive Smart Desk Room",
        "description": (
            "The Interactive Smart Desk Room has 12 clickable gear hotspots: monitors, light bar, monitor arm, standing desk, ergonomic chair, walking pad, dock, KVM switch, keyboard, mouse, mic, and headphones. Each hotspot opens the matching Smart Desk Dojo research guide."
        ),
        "pub": "Mon, 28 Dec 2026 19:44:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-interactive-smart-desk-room-2026-20261228",
    },
    {
        "slug": "pin-hall-effect-wireless-polling-2026",
        "article": "articles/best-budget-hall-effect-keyboards-under-100-2026.html",
        "eyebrow": "WIRELESS POLLING",
        "title": "Wireless, but Not 8K?",
        "description": (
            "An 8000 Hz polling claim belongs to the connection mode the listing names. Amazon lists the MonsGeek FUN60 Pro Tri-Mode at 8K wired and 1K on 2.4 GHz, while MonsGeek's own page says 8K on wired or 2.4 GHz, and Bluetooth is for typing without the cable."
        ),
        "pub": "Mon, 11 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-hall-effect-wireless-polling-2026-20261222",
    },
    {
        "slug": "pin-monitor-light-bars-color-temp-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "eyebrow": "COLOR TEMPERATURE",
        "title": "Warm Light or Cool Light?",
        "description": (
            "Monitor light bars differ in how warm or cool their light can go. The BenQ ScreenBar Halo 2 and ScreenBar Pro span 2700K to 6500K, the Quntis bars span 3000K to 6500K, and the SAMPHON RGB spans 2900K to 6000K."
        ),
        "pub": "Fri, 08 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-color-temp-2026-20261222",
    },
    {
        "slug": "pin-laptop-screen-extenders-hinges-2026",
        "article": "articles/laptop-screen-extenders-2026.html",
        "eyebrow": "HINGE BUILD",
        "title": "Check the Hinges Before You Buy",
        "description": (
            "Screen extenders live or die by their clamp-and-hinge engineering. The Hyangin triple uses a dual-pivot friction mechanism with metal-core brackets, rated for 5,000+ open-close cycles, while plastic hinges on budget extenders are the build-quality risk."
        ),
        "pub": "Thu, 07 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-laptop-screen-extenders-hinges-2026-20261222",
    },
    {
        "slug": "pin-monitor-light-bars-arm-clearance-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "eyebrow": "ARM CLEARANCE",
        "title": "Light Bar Meets Monitor Arm",
        "description": (
            "A light bar clamp and a monitor arm's VESA plate occupy the same narrow top edge of the monitor. On thin-bezel displays under 7 mm, offset the bar to one side to clear the arm bracket, and measure the bezel first."
        ),
        "pub": "Tue, 05 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-arm-clearance-2026-20261222",
    },
    {
        "slug": "pin-hall-effect-numpad-2026",
        "article": "articles/best-budget-hall-effect-keyboards-under-100-2026.html",
        "eyebrow": "NUMPAD LAYOUT",
        "title": "Hall Effect With a Numpad",
        "description": (
            "The Royal Kludge C98 HE is the budget hall effect pick for work that needs a number pad. It is a 98-key board with a numpad and volume knob, wired USB-C with 8K polling, and actuation from 0.01 to 3.5 mm."
        ),
        "pub": "Mon, 04 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-hall-effect-numpad-2026-20261222",
    },
    {
        "slug": "pin-laptop-screen-extenders-quad-2026",
        "article": "articles/laptop-screen-extenders-2026.html",
        "eyebrow": "QUAD EXTENDER",
        "title": "Four Screens in a Backpack",
        "description": (
            "The KYY X90G quad puts four 15.6-inch panels on a laptop, two on each side, and lists a weight of 4.8 lb. It draws up to 18W across all four panels, fits 15.6 to 17.3 inch laptops, and needs a powered USB-C hub for most laptops."
        ),
        "pub": "Sat, 02 Jan 2027 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-laptop-screen-extenders-quad-2026-20261222",
    },
    {
        "slug": "pin-monitor-light-bars-document-work-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "eyebrow": "DOCUMENT WORK",
        "title": "Reading Paper at Your Desk?",
        "description": (
            "For document review and detail work, the BenQ ScreenBar Pro is the brighter bar, with 1000+ lux at the desk against about 800 lux for the Halo 2. The Pro uses touch controls on the bar and fits curved monitors up to 1500R."
        ),
        "pub": "Thu, 31 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-document-work-2026-20261222",
    },
    {
        "slug": "pin-keychron-k2-he-vs-q1-he-case-2026",
        "article": "articles/keychron-k2-he-vs-q1-he-2026.html",
        "eyebrow": "CASE CHECK",
        "title": "K2 HE or Q1 HE? Check the Case",
        "description": (
            "The Keychron K2 HE and Q1 HE are both 75% wireless boards with magnetic switches and the Keychron Launcher web app. The K2 HE is a lighter tray-mount board around 1 kg, while the Q1 HE uses a gasket-mount aluminum case with a knob and weighs about 1.7 kg."
        ),
        "pub": "Tue, 29 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-keychron-k2-he-vs-q1-he-case-2026-20261222",
    },
    {
        "slug": "pin-laptop-screen-extenders-fit-2026",
        "article": "articles/laptop-screen-extenders-2026.html",
        "eyebrow": "LAPTOP FIT",
        "title": "Will It Fit Your Laptop?",
        "description": (
            "Screen extenders clamp to the laptop lid, and each model lists its own laptop size range. The Hyangin triple fits 13.3 to 17.3 inches, the Cybotioe 13 to 17 inches, the KYY X90G quad 15.6 to 17.3 inches, and the Breezy Life triple 13.3 to 16.5 inches."
        ),
        "pub": "Sun, 27 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-laptop-screen-extenders-fit-2026-20261222",
    },
    {
        "slug": "pin-monitor-light-bars-usb-power-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "eyebrow": "USB POWER",
        "title": "Light Bar Flickering?",
        "description": (
            "The BenQ ScreenBar Halo 2 requires 5V/3A USB-C power. Older monitor USB ports deliver only 5V/1A, and plugging in there may cause flickering, so a dedicated USB-C adapter or a USB-C dock is the fix listed on this page."
        ),
        "pub": "Sat, 26 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-usb-power-2026-20261222",
    },
    {
        "slug": "pin-hall-effect-arrows-2026",
        "article": "articles/best-budget-hall-effect-keyboards-under-100-2026.html",
        "eyebrow": "ARROW KEYS",
        "title": "Keep the Arrow Keys",
        "description": (
            "The MonsGeek FUN60 Pro is a 60% board with 61 keys and no arrow cluster or function row. The EPOMAKER HE68 Lite is a 65% board with 68 keys, so the arrow keys stay, and both list 8K wired polling."
        ),
        "pub": "Fri, 25 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-hall-effect-arrows-2026-20261222",
    },
    {
        "slug": "pin-laptop-screen-extenders-one-cable-2026",
        "article": "articles/laptop-screen-extenders-2026.html",
        "eyebrow": "ONE CABLE",
        "title": "One Cable, Three Screens",
        "description": (
            "The Cybotioe One-Cable is a 15.6-inch FHD triple screen extender that runs all three panels from a single USB-C cable with DisplayPort Alt Mode. It fits laptops from 13 to 17 inches and supports Windows, Mac, and ChromeOS."
        ),
        "pub": "Wed, 23 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-laptop-screen-extenders-one-cable-2026-20261222",
    },
    {
        "slug": "pin-monitor-light-bars-curved-fit-2026",
        "article": "articles/best-monitor-light-bars-2026.html",
        "eyebrow": "CURVED FIT",
        "title": "Curved Monitor? Fold the Light Bar",
        "description": (
            "On a 1000R curve, a straight light bar can touch in the center while the ends float and leak light onto the screen. Both BenQ bars fit curves up to 1500R, and the Quntis Curved RGB is a dual-bar foldable design for 1000R to 3000R."
        ),
        "pub": "Tue, 22 Dec 2026 16:00:00 GMT",
        "feed": "battlestation",
        "guid": "smartdeskdojo-pin-monitor-light-bars-curved-fit-2026-20261222",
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
            "ergonomic chairs, noise-canceling headphones, desk shelves, and "
            "under-desk heaters from Smart Desk Dojo."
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


def cover_checked(
    src: Image.Image,
    size: tuple[int, int],
    centering: tuple[float, float],
    label: str,
) -> Image.Image:
    """Cover crop that refuses to upscale. Spec pins use this."""
    scale = max(size[0] / src.width, size[1] / src.height)
    if scale > 1.001:
        die(f"{label}: refusing upscale {src.size} -> {size} (x{scale:.3f})")
    return cover(src, size, centering)


def smoothstep(t: float) -> float:
    return t * t * (3 - 2 * t)


def build_canvas(photo: Image.Image) -> Image.Image:
    photo_h = photo.height
    canvas = Image.new("RGBA", (W, H), (*BG, 255))
    canvas.paste(photo.convert("RGBA"), (0, 0))
    fade = min(200, photo_h)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for i in range(fade):
        t = smoothstep(i / (fade - 1)) if fade > 1 else 1
        y = photo_h - fade + i
        draw.line([(0, y), (W, y)], fill=(*BG, int(255 * t)))
    draw.rectangle([0, photo_h, W, H], fill=(*BG, 255))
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
    align: str = "center",
    left: int = 0,
) -> int:
    widths = [text_width(draw, ch, font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (center_x - total / 2) if align == "center" else left
    # One baseline for the whole string. Per-glyph "lt" tops lift commas
    # up to the cap line; "ls" keeps punctuation on the same baseline.
    string_box = draw.textbbox((0, 0), text, font=font, anchor="ls")
    baseline = y - string_box[1]
    height = 0
    for ch, width in zip(text, widths):
        box = draw.textbbox((x, baseline), ch, font=font, anchor="ls")
        draw.text((x, baseline), ch, font=font, fill=fill, anchor="ls")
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


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def make_spec_pin(pin: dict) -> Path:
    """Headline plus 2-4 spec bullets. Layouts differ so variations are not duplicates."""
    bullets = list(pin["bullets"])
    layout = pin.get("layout")
    if layout not in {"band", "rail", "ink"}:
        die(f"{pin['slug']}: layout must be band, rail, or ink")
    if not 2 <= len(bullets) <= 4:
        die(f"{pin['slug']}: expected 2-4 bullets, got {len(bullets)}")
    if not pin.get("guid"):
        die(f"{pin['slug']}: spec pin needs a non-permalink guid")
    if joined_title(pin["lines"]) != pin["title"]:
        die(f"{pin['slug']}: line breaks do not rebuild the title")
    fields = [
        ("title", pin["title"]),
        ("subtitle", pin.get("subtitle") or ""),
        ("eyebrow", pin["eyebrow"]),
        ("description", pin["description"]),
        ("bullets", " ".join(bullets)),
    ]
    for label, text in fields:
        if text:
            reject_banned(f"{pin['slug']} {label}", text)
            lowered = text.lower()
            for phrase in SPEC_BANNED:
                if phrase in lowered:
                    die(f"{pin['slug']} {label} contains banned phrase {phrase!r}: {text}")
    if len(pin["description"]) > 400:
        die(f"{pin['slug']} description is {len(pin['description'])} chars")

    fonts = REPO / "assets/fonts"
    title_size = int(pin.get("title_size", 70))
    bullet_size = int(pin.get("bullet_size", 38))
    title_font = load_face(fonts / "montserrat-latin-900.woff2", title_size)
    bullet_font = load_face(fonts / "montserrat-latin-800.woff2", bullet_size)
    sub_font = load_face(fonts / "montserrat-latin-800.woff2", 32)
    eyebrow_font = load_face(fonts / "montserrat-latin-800.woff2", EYEBROW_SIZE)
    badge_font = load_face(fonts / "montserrat-latin-800.woff2", BADGE_SIZE)
    accent = BLUE if pin.get("accent") == "blue" else CYAN
    photo_h = int(pin["photo_h"])
    if not 480 <= photo_h <= 980:
        die(f"{pin['slug']}: photo_h {photo_h} is outside 480-980")

    src = Image.open(local_image(pin["image"]))
    centering = tuple(pin.get("centering", (0.5, 0.5)))
    photo = cover_checked(src, (W, photo_h), centering, pin["slug"])
    canvas = build_canvas(photo)
    draw = ImageDraw.Draw(canvas)
    probe = ImageDraw.Draw(Image.new("RGB", (W, H), BG))

    left = 72
    marker = 16
    marker_gap = 14
    max_bullet = W - 56 - left - marker - marker_gap
    title_limit = (W - 72) if layout == "band" else (W - 56 - left)
    for line in pin["lines"]:
        tw, _ = text_size(probe, line, title_font)
        if tw > title_limit:
            die(f"{pin['slug']} title line is {tw}px (limit {title_limit}): {line}")
    for bullet in bullets:
        tw, _ = text_size(probe, bullet, bullet_font)
        if tw > max_bullet:
            die(f"{pin['slug']} bullet is {tw}px (limit {max_bullet}): {bullet}")
    subtitle = pin.get("subtitle") or ""
    sub_h = 0
    if subtitle:
        sub_w, sub_h = text_size(probe, subtitle, sub_font)
        if sub_w > W - 80:
            die(f"{pin['slug']} subtitle is {sub_w}px wide")

    _, eyebrow_h = text_size(probe, pin["eyebrow"], eyebrow_font)
    eyebrow_h = max(eyebrow_h, 24)
    title_line_h = max(text_size(probe, line, title_font)[1] for line in pin["lines"]) + 4
    bullet_h = max(text_size(probe, bullet, bullet_font)[1] for bullet in bullets)
    bullet_step = bullet_h + 18
    if layout == "band":
        band_h = title_line_h * len(pin["lines"]) + 32
        head_h = band_h
    else:
        band_h = 0
        head_h = title_line_h * len(pin["lines"])

    block = eyebrow_h + 14 + head_h + 20
    if layout == "ink":
        block += 20
    elif layout == "rail":
        block += 18
    if subtitle:
        block += sub_h + 18
    block += bullet_step * len(bullets) - 18

    badge_text = "SMARTDESKDOJO.COM"
    badge_tw, _ = text_size(probe, badge_text, badge_font)
    badge_h = 44
    badge_w = badge_tw + 44
    badge_top = H - 36 - badge_h
    top_bound = photo_h + 28
    bottom_bound = badge_top - 24
    room = bottom_bound - top_bound
    if block > room:
        die(f"{pin['slug']} text block is {block}px and the panel has {room}px")
    # Short photos leave a tall panel. Sit the type under the picture instead
    # of floating it in the middle of the black field.
    if photo_h <= 640:
        y = top_bound
    else:
        y = top_bound + max(0, (room - block) // 2)

    if layout == "rail":
        draw.rectangle([28, top_bound, 46, badge_top - 10], fill=accent)

    if layout == "band":
        draw_tracked(draw, W // 2, y, pin["eyebrow"], eyebrow_font, accent, tracking=3)
    else:
        draw_tracked(
            draw, 0, y, pin["eyebrow"], eyebrow_font, accent, tracking=3, align="left", left=left
        )
    y += eyebrow_h + 14

    if layout == "ink":
        draw.rectangle([left, y, W - 56, y + 10], fill=accent)
        y += 22
    elif layout == "rail":
        draw.rectangle([left, y, left + 84, y + 6], fill=accent)
        y += 18

    if layout == "band":
        draw.rectangle([0, y, W, y + band_h], fill=accent)
        ty = y + 16
        for line in pin["lines"]:
            draw.text((W // 2, ty), line, font=title_font, fill=BG, anchor="mt")
            ty += title_line_h
        y += band_h + 22
    else:
        for line in pin["lines"]:
            draw.text((left, y), line, font=title_font, fill=WHITE, anchor="lt")
            y += title_line_h
        y += 10

    if subtitle:
        anchor_x = W // 2 if layout == "band" else left
        anchor = "mt" if layout == "band" else "lt"
        draw.text((anchor_x, y), subtitle, font=sub_font, fill=accent, anchor=anchor)
        y += sub_h + 18

    for bullet in bullets:
        box = draw.textbbox((left + marker + marker_gap, y), bullet, font=bullet_font, anchor="lt")
        text_h = box[3] - y
        my = y + max(0, (text_h - marker) // 2)
        draw.rounded_rectangle([left, my, left + marker, my + marker], radius=4, fill=accent)
        draw.text((left + marker + marker_gap, y), bullet, font=bullet_font, fill=WHITE, anchor="lt")
        y += bullet_step

    badge_left = (W - badge_w) // 2
    draw.rounded_rectangle(
        [badge_left, badge_top, badge_left + badge_w, badge_top + badge_h],
        radius=badge_h // 2,
        outline=accent,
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
    canvas.save(dest, "JPEG", quality=90, subsampling=0, optimize=True)
    saved = Image.open(dest)
    if saved.size != (W, H) or saved.format != "JPEG":
        die(f"{dest.name} saved as {saved.format} {saved.size}")
    print(f"  {dest.relative_to(REPO)}  {dest.stat().st_size} bytes  from {pin['image']}")
    return dest


def make_pin(
    pin: dict,
    title_font: ImageFont.FreeTypeFont,
    subtitle_font: ImageFont.FreeTypeFont,
    eyebrow_font: ImageFont.FreeTypeFont,
    badge_font: ImageFont.FreeTypeFont,
) -> Path:
    if pin.get("bullets") is not None:
        return make_spec_pin(pin)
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


def article_url(pin: dict) -> str:
    article = pin.get("article", "").lstrip("/")
    if not article:
        return f"{SITE}/"
    return f"{SITE}/{article}"


def pub_datetime(pin: dict):
    parsed = parsedate_to_datetime(pin["pub"])
    if parsed is None:
        die(f"{pin['slug']}: bad pubDate {pin['pub']}")
    return parsed


def write_feeds(images: dict[str, Path]) -> list[Path]:
    FEED_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    by_feed: dict[str, list[dict]] = {feed["id"]: [] for feed in FEEDS}
    for pin in PINS:
        by_feed[pin["feed"]].append(pin)

    for feed in FEEDS:
        items = sorted(by_feed[feed["id"]], key=pub_datetime, reverse=True)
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
            url = article_url(pin)
            image_url = f"{SITE}/images/pins/{pin['slug']}.jpg"
            reject_banned(pin["slug"], pin["description"])
            if pin.get("guid"):
                guid_xml = f'      <guid isPermaLink="false">{xml_escape(pin["guid"])}</guid>'
            else:
                guid_xml = f'      <guid isPermaLink="true">{url}</guid>'
            lines.extend(
                [
                    "    <item>",
                    f"      <title>{xml_escape(pin['title'])}</title>",
                    f"      <link>{url}</link>",
                    guid_xml,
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
    seen_guids: set[str] = set()
    by_slug = {pin["slug"]: pin for pin in PINS}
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
            if link != f"{SITE}/" and (
                not link.startswith(f"{SITE}/") or not link.endswith(".html")
            ):
                die(f"bad link: {link}")
            gtext = (guid.text or "").strip()
            if gtext in seen_guids:
                die(f"duplicate guid: {gtext}")
            seen_guids.add(gtext)
            perma = guid.attrib.get("isPermaLink")
            filename = ""
            enclosure_peek = item.find("enclosure")
            if enclosure_peek is not None:
                filename = enclosure_peek.attrib.get("url", "").rsplit("/", 1)[-1]
            slug = filename[:-4] if filename.endswith(".jpg") else ""
            pin = by_slug.get(slug)
            if pin is None:
                die(f"feed image {filename} is not in PINS")
            if link != article_url(pin):
                die(f"link {link} does not match {article_url(pin)}")
            if pin.get("guid"):
                if perma != "false" or gtext != pin["guid"]:
                    die(f"guid mismatch for {slug}: {gtext}")
            elif perma != "true" or gtext != link:
                die(f"guid does not match link: {link}")
            if not date_re.match(pub):
                die(f"bad pubDate: {pub}")
            pubs.append(pub)
            if len(description) > 400 or len(description) < 40:
                die(f"description length {len(description)} for {link}")
            blob = f"{title} {description}"
            reject_banned(link, blob)
            if pin.get("bullets") is not None:
                lowered = blob.lower()
                for phrase in SPEC_BANNED:
                    if phrase in lowered:
                        die(f"{link} contains banned phrase {phrase!r}")
            if enclosure is None or media_el is None:
                die(f"missing enclosure or media:content for {link}")
            image_url = enclosure.attrib.get("url", "")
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
        parsed_pubs = [parsedate_to_datetime(pub) for pub in pubs]
        if any(stamp is None for stamp in parsed_pubs):
            die(f"{feed_path.name} has an unparseable pubDate")
        if parsed_pubs != sorted(parsed_pubs, reverse=True):
            die(f"{feed_path.name} pubDates are not strictly newest-first")
        if len(set(pubs)) != len(pubs):
            die(f"{feed_path.name} has duplicate pubDates")
        self_link = channel.find(f"{atom}link")
        if self_link is None or self_link.attrib.get("rel") != "self":
            die(f"{feed_path.name} missing atom:link")
    if seen != len(PINS):
        die(f"expected {len(PINS)} items, parsed {seen}")
    print(f"validated {len(feeds)} feeds, {seen} items, enclosure lengths match files")


def wrap_label(text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    if text_width(probe, text, font) <= max_w:
        return [text]
    # Break on hyphens so long filenames stay inside the column.
    chunks = text.split("-")
    lines = [chunks[0]]
    for chunk in chunks[1:]:
        trial = f"{lines[-1]}-{chunk}"
        if text_width(probe, trial, font) <= max_w:
            lines[-1] = trial
        else:
            lines.append(chunk)
    return lines[:3]


def contact_sheet(images: dict[str, Path], dest: Path, pins: list[dict] | None = None) -> None:
    pins = list(PINS if pins is None else pins)
    if not pins:
        die("contact sheet has no pins")
    font = load_face(REPO / "assets/fonts/montserrat-latin-800.woff2", 15)
    small = load_face(REPO / "assets/fonts/montserrat-latin-800.woff2", 14)
    thumb_w, thumb_h = 400, 600
    label_h = 96
    gap = 28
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
        lines = wrap_label(name, font, thumb_w - 8)
        for line_i, line in enumerate(lines):
            draw.text(
                (x + thumb_w / 2, y + thumb_h + 12 + line_i * 18),
                line,
                font=font,
                fill=WHITE,
                anchor="mt",
            )
        draw.text(
            (x + thumb_w / 2, y + thumb_h + 12 + len(lines) * 18 + 4),
            pin["eyebrow"],
            font=small,
            fill=CYAN,
            anchor="mt",
        )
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
        dest = OUT_DIR / f"{pin['slug']}.jpg"
        # Keep every committed JPEG so older enclosure lengths do not change.
        # New slugs have no file yet, so those pins are generated.
        if dest.is_file():
            images[pin["slug"]] = dest
            print(f"  keep {dest.relative_to(REPO)}")
        else:
            images[pin["slug"]] = make_pin(
                pin, title_font, subtitle_font, eyebrow_font, badge_font
            )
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
