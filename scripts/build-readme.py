#!/usr/bin/env python3
"""Generate README.md from config.json and the built SVGs.

Static artwork is pinned to one commit so the rendered images cannot change under the
README; the daily-refreshed activity charts intentionally stay on refs/heads/main. The
`<!-- images: ... -->` comment is the sha256 digest of every static image the README
references (excluding the live activity charts), so a digest change means the artwork
changed even when filenames did not.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from html import escape, unescape
import re
from pathlib import Path

from signal_config import ConfigError, load_config
from signal_theme import write_asset

ROOT = Path(__file__).resolve().parents[1]
SQUARES = ROOT / "assets" / "squares"
PLATES = ROOT / "assets" / "plates"
CFG = load_config()
PROFILE = CFG["profile"]
LIVE_BRANCH = "refs/heads/main"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def static_asset_names():
    names = ["hero", "footer", "readme-now", "readme-now-compact", "readme-about", "readme-about-compact",
             "readme-stack", "readme-stack-compact"]
    for sec in CFG["sections"]:
        sid = sec["id"]
        names += [f"readme-head-{sid}", f"readme-head-{sid}-compact"]
    return names


def asset_path(name, theme):
    return SQUARES / f"{name}-{theme}.svg"


def plate_path(plate):
    return PLATES / plate["file"]


def static_digest():
    """sha256 over every static SVG (name, bytes) and plate JPEG the README embeds; live activity is excluded."""
    h = sha256()
    for name in sorted(static_asset_names()):
        for theme in ("dark", "light"):
            path = asset_path(name, theme)
            if not path.exists():
                raise ConfigError(f"missing static asset: {path.name} (run the generators first)")
            h.update(f"{name}-{theme}.svg:{sha256(path.read_bytes()).hexdigest()}\n".encode("ascii"))
    for plate in CFG["plates"]:
        path = plate_path(plate)
        if not path.exists():
            raise ConfigError(f"missing plate image: {path.name}")
        h.update(f"{plate['file']}:{sha256(path.read_bytes()).hexdigest()}\n".encode("ascii"))
    return h.hexdigest()


def desc_of(name):
    """Readable description from the SVG itself so alt text always matches the artwork."""
    dark = asset_path(name, "dark").read_text(encoding="utf-8")
    light = asset_path(name, "light").read_text(encoding="utf-8")
    found = re.search(r"<desc[^>]*>(.*?)</desc>", dark, re.S)
    found_light = re.search(r"<desc[^>]*>(.*?)</desc>", light, re.S)
    if not found or not found_light:
        raise ConfigError(f"{name} SVGs are missing a <desc>")
    if found.group(1) != found_light.group(1):
        raise ConfigError(f"{name} dark and light descriptions differ")
    # <desc> is XML-escaped in the SVG; decode once so callers escape exactly once for HTML/Markdown.
    return " ".join(unescape(found.group(1)).split())


def build_readme(pin=None):
    if pin is not None and not SHA_RE.fullmatch(pin):
        raise ConfigError("--pin must be a full 40-character lowercase commit SHA")
    raw_base = PROFILE["raw_base"].rstrip("/")
    pin_ref = pin or LIVE_BRANCH
    static_prefix = f"{raw_base}/{pin_ref}/assets/squares/"
    live_prefix = f"{raw_base}/{LIVE_BRANCH}/assets/squares/"
    plate_prefix = f"{raw_base}/{pin_ref}/assets/plates/"

    def url(asset, theme):
        prefix = live_prefix if asset.startswith("activity") else static_prefix
        return f"{prefix}{asset}-{theme}.svg"

    def plate_cell(plate):
        img = (
            f'[<img src="{plate_prefix}{escape(plate["file"], quote=True)}" width="432" '
            f'alt="{escape(plate["alt"], quote=True)}">]({plate["url"]})'
        )
        title = f'**{plate["no"]} · [{escape(plate["tag"])}]({plate["url"]})**'
        caption = f'<sub>{escape(plate["caption"])}</sub>'
        return f"{img}<br><br>{title}<br>{caption}"

    def plates_table():
        lines = ["|  |  |", "| :---: | :---: |"]
        plates = CFG["plates"]
        for i in range(0, len(plates), 2):
            cells = [plate_cell(plate) for plate in plates[i:i + 2]]
            cells += [""] * (2 - len(cells))
            lines.append(f"| {cells[0]} | {cells[1]} |")
        return "\n".join(lines)

    def picture(name, width, alt, compact=None):
        theme_sources = []
        if compact:
            theme_sources += [
                f'  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="{url(compact, "dark")}">',
                f'  <source media="(max-width: 767px)" srcset="{url(compact, "light")}">',
            ]
        theme_sources += [
            f'  <source media="(prefers-color-scheme: dark)" srcset="{url(name, "dark")}">',
            f'  <img width="{width}" src="{url(name, "light")}" alt="{escape(alt, quote=True)}">',
        ]
        return "<picture>\n" + "\n".join(theme_sources) + "\n</picture>"

    blocks = [f"<!-- images: {static_digest()} -->"]
    blocks.append(picture("hero", 900, desc_of("hero")))
    blocks.append(picture("readme-now", 900, desc_of("readme-now"), compact="readme-now-compact"))
    blocks.append(picture("readme-head-about", 900, desc_of("readme-head-about"), compact="readme-head-about-compact"))
    blocks.append(picture("readme-about", 900, desc_of("readme-about"), compact="readme-about-compact"))
    blocks.append(picture("readme-head-stack", 900, desc_of("readme-head-stack"), compact="readme-head-stack-compact"))
    blocks.append(picture("readme-stack", 900, desc_of("readme-stack"), compact="readme-stack-compact"))
    blocks.append(picture("readme-head-activity", 900, desc_of("readme-head-activity"), compact="readme-head-activity-compact"))
    blocks.append(picture("activity", 900, desc_of("activity")))
    blocks.append(picture("readme-head-projects", 900, desc_of("readme-head-projects"), compact="readme-head-projects-compact"))

    project_lines = []
    for project in CFG["projects"]:
        project_lines.append(
            f"- **[{project['name']}]({project['url']})** — `{project['tag_en']}` · {project['desc_en']}"
        )
    blocks.append("\n".join(project_lines))
    blocks.append(plates_table())
    blocks.append(picture("footer", 900, desc_of("footer")))
    blocks.append(" · ".join(f"[{link['label']}]({link['href']})" for link in CFG["links"]))
    return "\n\n".join(blocks) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", help="full 40-character commit SHA for static artwork URLs")
    parser.add_argument("--check", action="store_true", help="verify README.md matches the generator instead of writing")
    args = parser.parse_args()
    readme_path = ROOT / "README.md"
    pin = args.pin
    if pin is not None and not SHA_RE.fullmatch(pin):
        parser.error("--pin must be a full 40-character lowercase commit SHA")
    if args.check and pin is None:
        current = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""
        found = set(re.findall(
            rf"raw\.githubusercontent\.com/{re.escape(PROFILE['repo'])}/([0-9a-f]{{40}})/assets/(?:squares|plates)/", current
        ))
        if len(found) > 1:
            raise SystemExit(f"README.md pins more than one commit: {sorted(found)}")
        pin = found.pop() if found else None
    generated = build_readme(pin)
    if args.check:
        current = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""
        if current == generated:
            print(f"README.md is up to date (pin: {pin or LIVE_BRANCH})")
            return
        raise SystemExit("README.md is out of date; run scripts/build-readme.py" + (f" --pin {pin}" if pin else ""))
    write_asset(readme_path, generated)
    print(f"wrote README.md ({len(generated):,} chars, pin: {pin or LIVE_BRANCH}, digest: {static_digest()[:12]}…)")


if __name__ == "__main__":
    main()
