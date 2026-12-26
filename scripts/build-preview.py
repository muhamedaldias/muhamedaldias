#!/usr/bin/env python3
"""Embed the local SVGs, config-driven copy and brand icons into a portable, offline preview."""
import json
import re
from html import escape
from pathlib import Path

from signal_config import load_config, section as section_cfg
from signal_theme import write_asset
from tech_icons import ICONS, STACK

ROOT = Path(__file__).resolve().parent.parent
SQUARES = ROOT / "assets" / "squares"
CFG = load_config()
PROFILE = CFG["profile"]
STRIP_ASSETS = (
    "hero", "activity", "footer", "readme-now", "readme-now-compact",
    "readme-head-about", "readme-head-about-compact", "readme-head-stack", "readme-head-stack-compact",
    "readme-head-activity", "readme-head-activity-compact", "readme-head-projects", "readme-head-projects-compact",
)


def desc_of(asset):
    raw = (SQUARES / f"{asset}-dark.svg").read_text(encoding="utf-8")
    found = re.search(r"<desc[^>]*>(.*?)</desc>", raw, re.S)
    if not found:
        raise ValueError(f"{asset}-dark.svg has no <desc>")
    return found.group(1)


def stack_chips():
    chips = []
    for name, slug, dark, light in STACK:
        chips.append(
            f'<span class="chip" style="--brand-dark:{dark};--brand-light:{light}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[slug]}"/></svg>'
            f"<b>{escape(name)}</b></span>"
        )
    return "".join(chips)


def logs_html():
    return "".join(
        f"<li><b>{escape(entry['tag'])}</b> <span>{escape(entry['en'])}</span></li>"
        for entry in CFG["about"]["log"]
    )


def project_cards():
    cards = []
    for project in CFG["projects"]:
        cards.append(
            f'<a href="{escape(project["url"], quote=True)}"><small>{escape(project["no"])} / {escape(project["tag_en"])}</small>'
            f'<br><strong>{escape(project["name"])} ↗</strong><p>{escape(project["desc_en"])}</p></a>'
        )
    return "\n".join(cards)


def social_links():
    return "".join(
        f'<a href="{escape(item["url"], quote=True)}">{escape(item["label"])} ↗</a>'
        for item in CFG["social"]
    )


def strip_picture(asset, compact_asset, alt, extra_class=""):
    cls = f"graphic strip {extra_class}".strip()
    return (
        f'<picture><source data-asset="{compact_asset}" media="(max-width:650px)">'
        f'<img class="{cls}" data-asset="{asset}" alt="{escape(alt, quote=True)}"></picture>'
    )


def strip_alt(section_id):
    sec = section_cfg(CFG, section_id)
    return f"{sec['no']} · {sec['ar']} · {sec['en']} / {sec['command']} — {sec['meta']}"


def section_label(section_id):
    sec = section_cfg(CFG, section_id)
    return f"{sec['no']} · {sec['ar']} — {sec['en']}"


def main():
    assets = {}
    for asset in STRIP_ASSETS:
        for theme in ("dark", "light"):
            path = SQUARES / f"{asset}-{theme}.svg"
            assets[f"{asset}-{theme}"] = path.read_text(encoding="utf-8")

    template = (ROOT / "scripts" / "preview-template.html").read_text(encoding="utf-8")
    tagline = CFG["tagline"]
    brand_a, _, brand_b = PROFILE["brand"].partition(" / ")
    now = CFG["now"]
    replacements = {
        "__NAME_EN__": escape(PROFILE["name_en"]),
        "__HANDLE__": escape(PROFILE["handle"]),
        "__HANDLE_URL__": escape(f"https://github.com/{PROFILE['handle']}", quote=True),
        "__BRAND_A__": escape(brand_a),
        "__BRAND_B__": escape(brand_b),
        "__IDENT_TAIL__": escape(PROFILE["ident"].rpartition("/")[2].strip()),
        "__TAGLINE_EN__": escape(tagline["en"]),
        "__TAGLINE_AR__": escape(tagline["ar"]),
        "__LOGS_HTML__": logs_html(),
        "__PROJECT_CARDS__": project_cards(),
        "__SOCIAL_LINKS__": social_links(),
        "__NOW_STRIP__": strip_picture(
            "readme-now", "readme-now-compact", f"{now['label_en']} · {now['label_ar']} — {now['en']} / {now['ar']}", "now"
        ),
        "__ABOUT_STRIP__": strip_picture("readme-head-about", "readme-head-about-compact", strip_alt("about")),
        "__STACK_STRIP__": strip_picture("readme-head-stack", "readme-head-stack-compact", strip_alt("stack")),
        "__ACTIVITY_STRIP__": strip_picture("readme-head-activity", "readme-head-activity-compact", strip_alt("activity")),
        "__PROJECTS_STRIP__": strip_picture("readme-head-projects", "readme-head-projects-compact", strip_alt("projects")),
        "__LABEL_ABOUT__": escape(section_label("about"), quote=True),
        "__LABEL_STACK__": escape(section_label("stack"), quote=True),
        "__LABEL_ACTIVITY__": escape(section_label("activity"), quote=True),
        "__LABEL_PROJECTS__": escape(section_label("projects"), quote=True),
        "__HERO_ALT__": escape(desc_of("hero"), quote=True),
        "__ACTIVITY_ALT__": escape(desc_of("activity"), quote=True),
        "__FOOTER_ALT__": escape(desc_of("footer"), quote=True),
    }
    # Keys allowed to appear more than once in the template.
    repeatable = {"__NAME_EN__", "__HANDLE__", "__TAGLINE_EN__", "__TAGLINE_AR__"}
    for key, value in replacements.items():
        count = template.count(key)
        if count == 0 or (count > 1 and key not in repeatable):
            raise SystemExit(f"preview-template.html must contain {key} once (found {count})")
        template = template.replace(key, value)
    if template.count("__ART__") != 1 or template.count("__STACK_CHIPS__") != 1:
        raise SystemExit("preview-template.html must keep one __ART__ and one __STACK_CHIPS__ placeholder")
    art = json.dumps(assets, ensure_ascii=False).replace("</", "<\\/")
    html_out = template.replace("__STACK_CHIPS__", stack_chips()).replace("__ART__", art)
    write_asset(ROOT / "signal-preview.html", html_out)
    print(f"wrote signal-preview.html ({len(html_out):,} chars, {len(assets)} embedded SVGs)")


if __name__ == "__main__":
    main()
