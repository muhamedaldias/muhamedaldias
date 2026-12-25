#!/usr/bin/env python3
"""Build static profile sections (about, stack, section headers) in the SIGNAL / Spectrum style.

Every file is a complete, script-free SVG with a dark and a light variant. Line endings are LF so
Windows and Linux rebuilds are byte-identical.
"""
from hashlib import sha256
from html import escape
from pathlib import Path

from signal_theme import (
    MONO,
    THEMES,
    document,
    gradient_stops,
    lin,
    rect,
    text,
    write_asset,
)
from tech_icons import ICONS, STACK

OUT = Path(__file__).resolve().parents[1] / "assets" / "squares"

LOG = [
    ("HEAD → SIGNAL", "Contribution squares become the profile itself"),
    ("VISION", "Ugritic sign recognition, on device"),
    ("INTERFACES", "Lumen: layers, masks, and browser-based image editing"),
    ("WORKFLOWS", "Checks and tooling for Arabic ↔ English translation"),
    ("RESEARCH", "CulturalDNA: inspectable taste recommendations"),
]

COMPACT_WRAP = {
    "HEAD → SIGNAL": ["Contribution squares become the profile", "itself"],
    "VISION": ["Ugritic sign recognition, on device"],
    "INTERFACES": ["Lumen: layers, masks, and", "browser-based image editing"],
    "WORKFLOWS": ["Checks and tooling for Arabic ↔ English", "translation"],
    "RESEARCH": ["CulturalDNA: inspectable taste", "recommendations"],
}

# Text width of "JavaScript" etc. at 12.2px bold, used only for the stack card heading offset.
CARD_CSS = (
    ".glare{opacity:0;animation:glare 9s ease-in-out infinite}"
    "@keyframes glare{0%,52%{opacity:0;transform:translateX(-280px)}60%{opacity:.85}"
    "82%{opacity:.4;transform:translateX(1120px)}88%,100%{opacity:0;transform:translateX(1120px)}}"
    "@media(prefers-reduced-motion:reduce){.glare{animation:none;opacity:0}}"
)


def mark(defs, body, c, x, y):
    """Four-square spectrum mark."""
    for i, col in enumerate(c["grad"]):
        body += rect(round(x + (i % 2) * 5.2, 2), round(y + (i // 2) * 5.2, 2), 4.2, 4.2, col, 1.2)
    return body


def heading(c, defs, body, w, title, command, note=None, size=22, y=33):
    """Shared card heading: mark, gradient title, mono command and optional right-hand note."""
    body = mark(defs, body, c, 18, y - 19)
    tx = 34 if size >= 20 else 32
    title_w = len(title) * size * 0.585
    defs += gradient_stops(c, "titleInk", x1=tx, x2=round(tx + title_w, 1))
    body += text(tx, y, title, size, "url(#titleInk)", weight=800)
    body += text(round(tx + title_w + 12, 1), y - 1, command, 14, c["muted"], weight=500, family=MONO)
    if note:
        body += text(w - 18, y - 1, note, 10, c["dim"], weight=600, anchor="end", spacing=1.3, family=MONO)
    return defs, body


def card_frame(w, h, rx=16):
    return f'<clipPath id="cardClip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'


def card_chrome(c, defs, w, h, rx=16):
    """Clip path, diagonal glare gradient and the animated light sweep element."""
    defs += card_frame(w, h, rx)
    defs += (
        '<linearGradient id="glareInk" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{c["sheen_color"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{c["sheen_color"]}" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="{c["sheen_color"]}" stop-opacity="0"/></linearGradient>'
    )
    glare = (
        f'<g transform="skewX(-18)"><rect class="glare" x="0" y="-12" width="170" height="{h + 24}" '
        'fill="url(#glareInk)"/></g>'
    )
    return defs, glare


def about(c, theme, compact):
    w, h = (392, 382) if compact else (900, 270)
    defs = ""
    body = ""
    defs, body = heading(c, defs, body, w, "about", "git log --graph", None if compact else "05 NODES",
                         size=21 if compact else 22, y=32)
    rx = 10
    top = 50
    rh = 58 if compact else 34
    gap = 6
    step = rh + gap
    first_cy = top + (19 if compact else rh / 2)
    tags = c["tags"]
    # connecting rail behind the commit nodes
    defs += lin(
        "railInk", 0, first_cy, 0, first_cy + step * (len(LOG) - 1),
        [(f"{i / (len(LOG) - 1):.2f}", col, ".55") for i, col in enumerate(tags)],
    )
    body += '<g class="rows">'
    rows = []
    for i, (tag, desc) in enumerate(LOG):
        ry = top + i * step
        col = tags[i]
        lines = COMPACT_WRAP[tag] if compact else [desc]
        rows.append(
            f'<g class="row" style="--i:{i}">'
            + rect(18, ry, w - 36, rh, c["plate"], rx, f'fill-opacity=".78" stroke="{c["line"]}" stroke-width="1"')
            + f'<circle class="ring" cx="{33 if compact else 38}" cy="{first_cy + i * step}" r="8.5" fill="none" '
              f'stroke="{col}" stroke-width="1.3" style="--i:{i}"/>'
            + rect(29 if compact else 34, round(first_cy + i * step - 4, 1), 8, 8, col, 2.4)
            + text(46 if compact else 56, round(ry + (21 if compact else 22.5), 1), tag,
                   13.4 if compact else 14.5, col, weight=700, spacing=.3, family=MONO)
            + "".join(
                text(46 if compact else 244, round(ry + (38 if compact else 22.5) + j * 15, 1), line,
                     13.2 if compact else 15.8, c["fg"], weight=500)
                for j, line in enumerate(lines)
            )
            + ("" if compact else text(w - 28, round(ry + 22.5, 1), sha256(tag.encode()).hexdigest()[:7],
                                        11, c["dim"], weight=600, anchor="end", spacing=.6, family=MONO))
            + "</g>"
        )
    body += "".join(rows) + "</g>"
    defs, glare = card_chrome(c, defs, w, h)
    body += glare
    css = (
        ".row{animation:rowIn 7s ease-in-out infinite;animation-delay:calc(var(--i)*.18s)}"
        "@keyframes rowIn{0%,100%{opacity:.94}50%{opacity:1}}"
        ".ring{transform-box:fill-box;transform-origin:center;animation:ring 5.6s ease-out infinite;"
        "animation-delay:calc(var(--i)*.65s)}"
        "@keyframes ring{0%{transform:scale(.55);opacity:.85}55%{transform:scale(1.75);opacity:0}"
        "100%{transform:scale(1.75);opacity:0}}"
        + CARD_CSS
        + "@media(prefers-reduced-motion:reduce){.row,.ring{animation:none}.ring{opacity:0}}"
    )
    title = "about · git log --graph"
    desc = (
        "About panel styled as a git log. Five nodes: HEAD → SIGNAL, Contribution squares become the profile itself; "
        "VISION, Ugritic sign recognition, on device; INTERFACES, Lumen: layers, masks, and browser-based image "
        "editing; WORKFLOWS, Checks and tooling for Arabic ↔ English translation; RESEARCH, CulturalDNA: inspectable "
        "taste recommendations."
    )
    # wrap body with the glare inside the rounded card clip
    inner = f'<g clip-path="url(#cardClip)">{body}</g>'
    return document(w, h, title, desc, c, defs, inner, css=css, base_css="", rx=16, intrinsic=True)


def stack(c, theme, compact):
    w, h = (392, 190) if compact else (900, 132)
    defs = ""
    body = ""
    defs, body = heading(c, defs, body, w, "stack", "ls ~/stack", None if compact else "08 TOOLS / BRAND MARKS",
                         size=20 if compact else 22, y=32)
    cols = 4 if compact else 8
    rows = 2 if compact else 1
    left, right = 18, 18
    gap = 7 if compact else 8
    tile_w = (w - left - right - (cols - 1) * gap) // cols
    tile_h = 58 if compact else 72
    top = 44 if compact else 47
    body += '<g class="tiles">'
    for i, (name, slug, dark, light) in enumerate(STACK):
        brand = dark if theme == "dark" else light
        tx = left + (i % cols) * (tile_w + gap)
        ty = top + (i // cols) * (tile_h + gap)
        size = 24 if compact else 28
        scale = size / 24
        ix = round(tx + (tile_w - size) / 2, 2)
        iy = ty + (7 if compact else 10)
        label_y = round(ty + (47 if compact else 58), 1)
        body += (
            f'<g class="tile" style="--i:{i}">'
            + rect(tx, ty, tile_w, tile_h, c["plate"], 12, f'fill-opacity=".88" stroke="{c["line"]}" stroke-width="1"')
            + f'<rect x="{tx + .75}" y="{ty + .75}" width="{tile_w - 1.5}" height="{tile_h - 1.5}" rx="11.25" '
              f'fill="none" stroke="{brand}" stroke-opacity=".38" stroke-width="1.2"/>'
            + f'<circle class="tileGlow" cx="{round(tx + tile_w / 2, 1)}" cy="{round(iy + size / 2, 1)}" '
              f'r="{20 if compact else 25}" fill="{brand}" fill-opacity=".20" opacity=".6" style="--i:{i}"/>'
            + f'<g transform="translate({ix} {iy}) scale({scale:.4f})">'
              f'<g class="icon" style="--i:{i}"><path d="{ICONS[slug]}" fill="{brand}"/></g></g>'
            + text(round(tx + tile_w / 2, 1), label_y, name, 11.2 if compact else 12.2, c["fg"],
                   weight=700, anchor="middle", spacing=.2)
            + "</g>"
        )
    body += "</g>"
    defs, glare = card_chrome(c, defs, w, h)
    body += glare
    css = (
        ".icon{animation:bob 6.4s ease-in-out infinite;animation-delay:calc(var(--i)*.42s)}"
        "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}"
        ".tileGlow{animation:tileGlow 6.8s ease-in-out infinite;animation-delay:calc(var(--i)*.42s)}"
        "@keyframes tileGlow{0%,100%{opacity:.4}50%{opacity:1}}"
        + CARD_CSS
        + "@media(prefers-reduced-motion:reduce){.icon,.tileGlow{animation:none}.tileGlow{opacity:1}}"
    )
    title = "stack · ls ~/stack"
    desc = "Stack: " + ", ".join(name for name, *_ in STACK) + " — real brand marks with per-theme contrast colours."
    inner = f'<g clip-path="url(#cardClip)">{body}</g>'
    return document(w, h, title, desc, c, defs, inner, css=css, base_css="", rx=16, intrinsic=True)


def section_header(c, theme, slug, title, qualifier, width):
    w, h = width, 46
    defs = ""
    body = ""
    mark(defs, body, c, 16, 18)
    title_w = len(title) * 24 * 0.585
    defs += gradient_stops(c, "hdrInk", x1=33, x2=round(33 + title_w, 1))
    body += text(33, 31.5, title, 24, "url(#hdrInk)", weight=800)
    body += text(w - 16, 30.5, qualifier, 13.5, c["muted"], weight=500, anchor="end", family=MONO)
    defs += gradient_stops(c, "hdrBar")
    body += (
        f'<rect class="bar" x="33" y="38" width="{title_w:.0f}" height="2.4" rx="1.2" fill="url(#hdrBar)"/>'
    )
    css = (
        ".bar{transform-box:fill-box;transform-origin:left center;animation:bar 5.2s ease-in-out infinite}"
        "@keyframes bar{0%,100%{transform:scaleX(.55);opacity:.75}50%{transform:scaleX(1);opacity:1}}"
        "@media(prefers-reduced-motion:reduce){.bar{animation:none}}"
    )
    desc = f"{title} · {qualifier}"
    return document(w, h, desc, desc, c, defs, body, css=css, base_css="", rx=14, intrinsic=True)


def render(theme):
    c = THEMES[theme]
    outputs = {
        "readme-about-compact": about(c, theme, True),
        "readme-about": about(c, theme, False),
        "readme-stack-compact": stack(c, theme, True),
        "readme-stack": stack(c, theme, False),
        "readme-activity": section_header(c, theme, "activity", "activity", "public contribution calendar", 440),
        "readme-projects": section_header(c, theme, "projects", "projects", "selected work", 330),
    }
    return outputs


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        for name, content in render(theme).items():
            write_asset(OUT / f"{name}-{theme}.svg", content)
            print(f"wrote {name}-{theme}.svg ({len(content)} chars)")
