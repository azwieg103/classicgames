#!/usr/bin/env python3
"""Fail the release if README.md is missing the version, changelog, shots, or install steps."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
readme = (ROOT / "README.md").read_text(encoding="utf-8")
shots = [
    "docs/screenshots/pinball.png",
    "docs/screenshots/minesweeper.png",
    "docs/screenshots/solitaire.png",
    "docs/screenshots/rodent.png",
    "docs/screenshots/oz.png",
    "docs/screenshots/westward.png",
]
errors = []
if "## Changelog" not in readme:
    errors.append("README.md needs a ## Changelog section")
if version not in readme:
    errors.append(f"README.md must mention version {version}")
if "dnf install" not in readme:
    errors.append("README.md needs current AlmaLinux install instructions")
if "classicgames.exe" not in readme:
    errors.append("README.md needs current Windows install instructions")
if "Start Menu" not in readme:
    errors.append("README.md must describe the Windows Start Menu shortcuts")
if ".config/classicgames" not in readme:
    errors.append("README.md must document the Linux settings directory")
for shot in shots:
    if shot not in readme:
        errors.append(f"README.md must embed {shot}")
    if not (ROOT / shot).is_file():
        errors.append(f"missing screenshot file {shot}")
if errors:
    print("README release check failed:", file=sys.stderr)
    for item in errors:
        print(f"  - {item}", file=sys.stderr)
    sys.exit(1)
print(f"README.md is ready for version {version}")
