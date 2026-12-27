#!/usr/bin/env python3
"""Validate generated .ipynb notebooks for valid JSON, UTF-8, links, and zero leaked secrets."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"semrtkn-pat-[A-Za-z0-9_-]{10,}",
    r"SEMRUSH_API_KEY\s*=\s*\S+",
    r"sk-[A-Za-z0-9]{20,}",
]


def validate_notebook(path: Path) -> list[str]:
    errors: list[str] = []
    raw = path.read_text(encoding="utf-8")

    for pat in SECRET_PATTERNS:
        if re.search(pat, raw):
            errors.append(f"{path.name}: matched secret pattern {pat}")

    try:
        nb = json.loads(raw)
    except json.JSONDecodeError as exc:
        return [f"{path.name}: invalid JSON ({exc})"]

    if nb.get("nbformat") != 4:
        errors.append(f"{path.name}: expected nbformat=4")
    if not nb.get("metadata", {}).get("title"):
        errors.append(f"{path.name}: missing metadata.title")
    cells = nb.get("cells", [])
    if not cells:
        errors.append(f"{path.name}: no cells found")
    elif cells[0].get("cell_type") != "markdown":
        errors.append(f"{path.name}: first cell is not markdown")

    text = "".join(cells[0].get("source", [])) if cells else ""
    if "https://" not in text:
        errors.append(f"{path.name}: no HTTPS links found in first cell")

    return errors


def main() -> int:
    nb_dir = Path(__file__).parent / "notebooks"
    files = sorted(nb_dir.glob("*.ipynb"))
    if not files:
        print("No .ipynb files found in notebooks/")
        return 1

    all_errors: list[str] = []
    for nb_file in files:
        all_errors.extend(validate_notebook(nb_file))

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}")
        return 1

    print(f"OK: validated {len(files)} notebook(s) with 0 errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
