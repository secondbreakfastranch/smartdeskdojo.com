#!/usr/bin/env python3
"""Run the local Pinterest pin generator.

Pins and RSS feeds are produced by scripts/generate_pinterest_pins.py
from on-site images only. This entry point does not download anything.
"""

import runpy
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent / "scripts" / "generate_pinterest_pins.py"
sys.argv[0] = str(TARGET)
runpy.run_path(str(TARGET), run_name="__main__")
