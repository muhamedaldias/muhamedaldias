#!/usr/bin/env python3
"""Embed the local SVGs and original brand icons into a portable, offline preview."""
import json
from html import escape
from pathlib import Path

from signal_theme import write_asset
from tech_icons import ICONS, STACK

ROOT = Path(__file__).resolve().parent.parent


def stack_chips():
    chips = []
    for name, slug, dark, light in STACK:
        chips.append(
            f'<span class="chip" style="--brand-dark:{dark};--brand-light:{light}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[slug]}"/></svg>'
            f"<b>{escape(name)}</b></span>"
        )
    return "".join(chips)


def main():
    names = (f"{section}-{theme}" for section in ("hero", "activity", "footer") for theme in ("dark", "light"))
    assets = {
        name: (ROOT / "assets" / "squares" / f"{name}.svg").read_text(encoding="utf-8")
        for name in names
    }
    template = (ROOT / "scripts" / "preview-template.html").read_text(encoding="utf-8")
    assert template.count("__ART__") == 1
    assert template.count("__STACK_CHIPS__") == 1
    art = json.dumps(assets, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("__STACK_CHIPS__", stack_chips()).replace("__ART__", art)
    write_asset(ROOT / "signal-preview.html", html)
    print(f"wrote signal-preview.html ({len(html):,} chars, {len(assets)} embedded SVGs)")


if __name__ == "__main__":
    main()
