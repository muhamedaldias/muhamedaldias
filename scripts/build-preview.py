#!/usr/bin/env python3
"""Embed the six local SVGs into a portable, offline preview."""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
names = (f"{section}-{theme}" for section in ("hero", "activity", "footer") for theme in ("dark", "light"))
assets = {
    name: (root / "assets" / "squares" / f"{name}.svg").read_text(encoding="utf-8")
    for name in names
}
template=(root / "scripts/preview-template.html").read_text(encoding="utf-8")
assert template.count("__ART__") == 1
(root / "signal-preview.html").write_text(template.replace("__ART__", json.dumps(assets, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")
