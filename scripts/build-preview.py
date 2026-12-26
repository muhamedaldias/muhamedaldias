#!/usr/bin/env python3
"""Embed the local SVGs, config-driven copy and brand icons into a portable, offline preview."""
import json
import re
from base64 import b64encode
from html import escape, unescape
from pathlib import Path

from signal_config import load_config, section as section_cfg
from signal_theme import CHAPTERS, arabic_indic, roman_numeral, write_asset
from tech_icons import BRAND, ICONS

ROOT = Path(__file__).resolve().parent.parent
SQUARES = ROOT / "assets" / "squares"
PLATES = ROOT / "assets" / "plates"
CFG = load_config()
PROFILE = CFG["profile"]
LAYER_LABELS = {"languages": "LANGUAGES", "frameworks": "FRAMEWORKS", "tools": "TOOLS", "cloud": "CLOUD"}
LAYER_VARS = ("var(--cyan)", "var(--blue)", "var(--violet)", "var(--pink)")
CH_VARS = {"about": "var(--cyan)", "stack": "var(--blue)", "activity": "var(--violet)", "projects": "var(--pink)"}
USAGE_WORD = {"daily": "daily", "building": "building now", "learning": "learning now"}
USAGE_VAR = {"daily": "var(--mint)", "building": "var(--violet)", "learning": "var(--pink)"}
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
    return " ".join(unescape(found.group(1)).split())


def stack_chips():
    """Four spectral layer lanes; every tool carries its real brand mark and honest usage word."""
    groups = []
    for li, layer in enumerate(CFG["stack"]["layers"]):
        chips = []
        for item in layer["items"]:
            slug, usage = item["slug"], item["usage"]
            label, dark, light = BRAND[slug]
            chips.append(
                f'<span class="chip" style="--brand-dark:{dark};--brand-light:{light};--usage:{USAGE_VAR[usage]}">'
                f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[slug]}"/></svg>'
                f'<span class="chip-text"><b>{escape(label)}</b>'
                f'<small class="mono"><i aria-hidden="true"></i>{USAGE_WORD[usage]}</small></span></span>'
            )
        name = LAYER_LABELS[layer["id"]]
        groups.append(
            f'<article class="layer" style="--accent:{LAYER_VARS[li % len(LAYER_VARS)]}">'
            f'<h3 class="mono"><span>LAYER {li + 1:02d}</span><b>{name}</b><i>{len(layer["items"]):02d}</i></h3>'
            f'<div class="chips">{"".join(chips)}</div></article>'
        )
    return '<div class="layers">' + "".join(groups) + "</div>"


def ordered_sections():
    by_id = {sec["id"]: sec for sec in CFG["sections"]}
    return [by_id[sid] for sid in CHAPTERS]


def chapter_nav():
    """Desktop rail: chapter navigation with Roman badge, stage and Arabic-Indic folio."""
    links = []
    for sec in ordered_sections():
        links.append(
            f'<a class="ch-link" href="#{sec["id"]}" style="--ch:{CH_VARS[sec["id"]]}">'
            f'<span class="ch-roman">{sec["roman"]}</span>'
            f'<span class="ch-name">{escape(sec["en"].capitalize())}<small class="mono">{escape(sec["stage_en"])}</small></span>'
            f'<span class="ch-folio mono" lang="ar" dir="rtl">{escape(sec["no_ar"])}</span></a>'
        )
    return '<nav class="chapters" aria-label="Signal path chapters">' + "".join(links) + "</nav>"


def chapter_band():
    """Mobile only (<=650px): horizontally scrolling chapter pills with a soft edge fade."""
    links = []
    for sec in ordered_sections():
        links.append(
            f'<a href="#{sec["id"]}" style="--ch:{CH_VARS[sec["id"]]}">'
            f'<b>{sec["roman"]}</b><span>{escape(sec["en"].capitalize())}</span>'
            f'<em lang="ar" dir="rtl">{escape(sec["no_ar"])}</em></a>'
        )
    return '<nav class="chapter-band" aria-label="Signal path chapters">' + "".join(links) + "</nav>"


def beat_html(section_id):
    """Bilingual editorial beat that opens each chapter right after its strip."""
    sec = section_cfg(CFG, section_id)
    return (
        f'<div class="beat" style="--ch:{CH_VARS[section_id]}">'
        f'<span class="beat-tag mono"><b>{escape(sec["roman"])}</b> · {escape(sec["stage_en"])} · '
        f'<span lang="ar" dir="rtl">{escape(sec["stage_ar"])}</span> · <em>{escape(sec["no_ar"])}</em></span>'
        f'<p class="beat-en">{escape(sec["beat_en"])}</p>'
        f'<p class="beat-ar" lang="ar" dir="rtl">{escape(sec["beat_ar"])}</p></div>'
    )


def plates_html():
    """Field plates embedded as JPEG data URIs so the preview stays a single offline file."""
    figures = []
    for plate in CFG["plates"]:
        path = PLATES / plate["file"]
        if not path.exists():
            raise SystemExit(f"missing plate image: {path.name}")
        data = b64encode(path.read_bytes()).decode("ascii")
        figures.append(
            f'<figure class="plate"><a href="{escape(plate["url"], quote=True)}">'
            f'<img src="data:image/jpeg;base64,{data}" width="780" height="516" loading="lazy" decoding="async" '
            f'alt="{escape(plate["alt"], quote=True)}"></a>'
            f'<figcaption><span class="plate-tag mono"><b>{arabic_indic(plate["no"])}</b>'
            f'<i class="leader" aria-hidden="true"></i>FIELD PLATE</span>'
            f'<strong class="plate-title">{escape(plate["tag"])}</strong>'
            f'<p>{escape(plate["caption"])}</p></figcaption></figure>'
        )
    return '<div class="plates">' + "".join(figures) + "</div>"


def logs_html():
    return "".join(
        f"<li><b>{escape(entry['tag'])}</b> <span>{escape(entry['en'])}</span></li>"
        for entry in CFG["about"]["log"]
    )


def project_cards():
    cards = []
    for i, project in enumerate(CFG["projects"]):
        ch = LAYER_VARS[i % len(LAYER_VARS)]
        cards.append(
            f'<a href="{escape(project["url"], quote=True)}" style="--ch:{ch}">'
            f'<span class="card-top mono"><b>{roman_numeral(int(project["no"]))}</b>'
            f'<span class="card-tag">{escape(project["tag_en"])}</span>'
            f'<i class="leader" aria-hidden="true"></i>'
            f'<span class="card-arrow" aria-hidden="true">↗</span></span>'
            f'<strong>{escape(project["name"])}</strong><p>{escape(project["desc_en"])}</p></a>'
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
    return (
        f"Chapter {sec['roman']} · {sec['ar']} ({sec['en']}) · {sec['stage_en']} / {sec['stage_ar']} — "
        f"{sec['command']} · {sec['meta']}. {sec['beat_en']} / {sec['beat_ar']}"
    )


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
        "__CHAPTER_NAV__": chapter_nav(),
        "__CHAPTER_BAND__": chapter_band(),
        "__BEAT_ABOUT__": beat_html("about"),
        "__BEAT_STACK__": beat_html("stack"),
        "__BEAT_ACTIVITY__": beat_html("activity"),
        "__BEAT_PROJECTS__": beat_html("projects"),
        "__LOGS_HTML__": logs_html(),
        "__PROJECT_CARDS__": project_cards(),
        "__PLATES_HTML__": plates_html(),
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
