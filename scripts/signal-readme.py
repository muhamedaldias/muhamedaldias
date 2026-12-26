#!/usr/bin/env python3
"""Build static profile sections (bilingual strips, NOW line, about, stack) in the SIGNAL / Spectrum style.

Personal copy comes from config.json; artwork is config-driven and deterministic. Every file is a
complete, script-free SVG with a dark and a light variant. Line endings are LF so Windows and Linux
rebuilds are byte-identical.
"""
from hashlib import sha256
from html import escape
from pathlib import Path

from signal_config import load_config, section as section_cfg
from signal_theme import (
    MONO,
    THEMES,
    arabic,
    document,
    gradient_stops,
    lin,
    rect,
    text,
    write_asset,
)
from tech_icons import ICONS, STACK

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "squares"
CFG = load_config()

CARD_CSS = (
    ".glare{opacity:0;animation:glare 9s ease-in-out infinite}"
    "@keyframes glare{0%,52%{opacity:0;transform:translateX(-280px)}60%{opacity:.85}"
    "82%{opacity:.4;transform:translateX(1120px)}88%,100%{opacity:0;transform:translateX(1120px)}}"
    "@media(prefers-reduced-motion:reduce){.glare{animation:none;opacity:0}}"
)


def mark(c, x, y, size=4.2, step=5.2, rx=1.2):
    """Four-square spectrum mark."""
    out = ""
    for i, col in enumerate(c["grad"]):
        out += rect(round(x + (i % 2) * step, 2), round(y + (i // 2) * step, 2), size, size, col, rx)
    return out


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
    w, h = (392, 348) if compact else (900, 234)
    sec = section_cfg(CFG, "about")
    log = CFG["about"]["log"]
    tags = c["tags"]
    defs = ""
    body = ""
    rx = 10
    top = 16 if compact else 20
    rh = 58 if compact else 34
    gap = 6
    step = rh + gap
    first_cy = top + (19 if compact else rh / 2)
    # connecting rail behind the commit nodes
    defs += lin(
        "railInk", 0, first_cy, 0, first_cy + step * (len(log) - 1),
        [(f"{i / max(1, len(log) - 1):.2f}", tags[i % len(tags)], ".55") for i in range(len(log))],
    )
    body += '<g class="rows">'
    for i, entry in enumerate(log):
        ry = top + i * step
        col = tags[i % len(tags)]
        tag = entry["tag"]
        lines = entry["compact"] if compact else [entry["en"]]
        body += (
            f'<g class="row" style="--i:{i}">'
            + rect(18, ry, w - 36, rh, c["plate"], rx, f'fill-opacity=".78" stroke="{c["line"]}" stroke-width="1"')
            + (f'<rect x="{(32.4 if compact else 37.4)}" y="{round(first_cy + i * step, 1)}" width="1.2" '
               f'height="{step if i < len(log) - 1 else 0}" fill="{col}" fill-opacity=".55"/>')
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
    body += "</g>"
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
    title = f"{sec['ar']} · about · git log --graph"
    desc = (
        "About panel styled as a git log. "
        + "; ".join(f"{entry['tag']} — {entry['en']}" for entry in log)
        + "."
    )
    # wrap body with the glare inside the rounded card clip
    inner = f'<g clip-path="url(#cardClip)">{body}</g>'
    return document(w, h, title, desc, c, defs, inner, css=css, base_css="", rx=16, intrinsic=True)


def stack(c, theme, compact):
    w, h = (392, 155) if compact else (900, 104)
    sec = section_cfg(CFG, "stack")
    defs = ""
    body = ""
    cols = 4 if compact else 8
    rows = 2 if compact else 1
    left, right = 18, 18
    gap = 7 if compact else 8
    tile_w = round((w - left - right - (cols - 1) * gap) / cols, 2)
    tile_h = 58 if compact else 72
    top = 16
    body += '<g class="tiles">'
    for i, (name, slug, dark, light) in enumerate(STACK):
        brand = dark if theme == "dark" else light
        tx = round(left + (i % cols) * (tile_w + gap), 2)
        ty = top + (i // cols) * (tile_h + gap)
        size = 24 if compact else 28
        scale = size / 24
        ix = round(tx + (tile_w - size) / 2, 2)
        iy = ty + (7 if compact else 10)
        label_y = round(ty + (47 if compact else 58), 1)
        body += (
            f'<g class="tile" style="--i:{i}">'
            + rect(tx, ty, tile_w, tile_h, c["plate"], 12, f'fill-opacity=".88" stroke="{c["line"]}" stroke-width="1"')
            + f'<rect x="{round(tx + .75, 2)}" y="{ty + .75}" width="{round(tile_w - 1.5, 2)}" height="{tile_h - 1.5}" rx="11.25" '
              f'fill="none" stroke="{brand}" stroke-opacity=".38" stroke-width="1.2"/>'
            + f'<circle class="tileGlow" cx="{round(tx + tile_w / 2, 2)}" cy="{round(iy + size / 2, 2)}" '
              f'r="{20 if compact else 25}" fill="{brand}" fill-opacity=".20" opacity=".6" style="--i:{i}"/>'
            + f'<g transform="translate({ix} {iy}) scale({scale:.4f})">'
              f'<g class="icon" style="--i:{i}"><path d="{ICONS[slug]}" fill="{brand}"/></g></g>'
            + text(round(tx + tile_w / 2, 2), label_y, name, 11.2 if compact else 12.2, c["fg"],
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
    title = f"{sec['ar']} · stack · ls ~/stack"
    desc = "Stack: " + ", ".join(name for name, *_ in STACK) + " — real brand marks with per-theme contrast colours."
    inner = f'<g clip-path="url(#cardClip)">{body}</g>'
    return document(w, h, title, desc, c, defs, inner, css=css, base_css="", rx=16, intrinsic=True)


def _pulse_css(dx, blip_dur=6.2):
    return (
        ".pulse{animation:pulse 3.2s ease-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes pulse{0%{opacity:.95;transform:scale(1)}70%{opacity:.2;transform:scale(2.4)}100%{opacity:0;transform:scale(2.4)}}"
        f".blip{{animation:blip {blip_dur}s cubic-bezier(.35,0,.25,1) infinite}}"
        f"@keyframes blip{{0%,12%{{transform:translateX(0);opacity:0}}16%{{opacity:1}}60%{{opacity:.9}}74%,100%{{transform:translateX({dx}px);opacity:0}}}}"
        "@media(prefers-reduced-motion:reduce){.pulse,.blip{animation:none}.blip{opacity:0}.pulse{opacity:.8}}"
    )


def _blip_gradient(c):
    return (
        '<linearGradient id="blipInk" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{c["cyan"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{c["violet"]}"/>'
        f'<stop offset="1" stop-color="{c["pink"]}" stop-opacity="0"/></linearGradient>'
    )


def section_strip(c, theme, sec, compact):
    """Unified bilingual section strip: number, Arabic title, EN mono command, hairline, signal pulse."""
    w, h = (440, 68) if compact else (900, 66)
    defs = _blip_gradient(c)
    body = ""
    if compact:
        x0, x1, rule_y = 18, 422, 59
        body += mark(c, 18, 18, size=4.0, step=5.0, rx=1.1)
        defs += gradient_stops(c, "noInk", x1=40, x2=66)
        body += text(40, 32, sec["no"], 13.5, "url(#noInk)", weight=800, spacing=.8, family=MONO)
        body += f'<rect x="68" y="15" width="1" height="21" fill="{c["line2"]}" fill-opacity=".8"/>'
        body += arabic(80, 33, sec["ar"], 24, c["fg"], weight=700, anchor="end")
        body += text(396, 31, sec["en"], 10.6, c["muted"], weight=800, anchor="end", spacing=1.7, family=MONO)
        body += f'<circle cx="412" cy="27" r="3" fill="{c["mint"]}"/>'
        body += f'<circle class="pulse" cx="412" cy="27" r="3" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
        body += text(18, 51, "$", 11.2, c["cyan"], weight=700, family=MONO)
        body += text(29, 51, sec["command"], 11.2, c["muted"], weight=500, family=MONO)
        body += text(422, 51, sec["meta"], 9.4, c["dim"], weight=700, anchor="end", spacing=1.1, family=MONO)
        blip_w, blip_x = 40, 18
    else:
        x0, x1, rule_y = 22, 878, 57
        body += mark(c, 22, 23, size=4.6, step=5.8, rx=1.3)
        defs += gradient_stops(c, "noInk", x1=48, x2=76)
        body += text(48, 41.5, sec["no"], 16, "url(#noInk)", weight=800, spacing=1.1, family=MONO)
        body += f'<rect x="90" y="16" width="1" height="32" fill="{c["line2"]}" fill-opacity=".75"/>'
        body += arabic(114, 44, sec["ar"], 31, c["fg"], weight=700, anchor="end")
        body += (
            f'<text x="240" y="42" font-family="{MONO}" font-size="12.6" font-weight="800" letter-spacing="1.5" '
            f'fill="{c["fg"]}">{escape(sec["en"])} <tspan fill="{c["muted"]}" font-weight="500" letter-spacing=".2">'
            f'/ {escape(sec["command"])}</tspan></text>'
        )
        body += text(852, 41, sec["meta"], 10.5, c["dim"], weight=700, anchor="end", spacing=1.3, family=MONO)
        body += f'<circle cx="872" cy="36" r="3.2" fill="{c["mint"]}"/>'
        body += f'<circle class="pulse" cx="872" cy="36" r="3.2" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
        blip_w, blip_x = 46, 22
    defs += lin("headRule", x0, 0, x1, 0, [("0", c["cyan"], ".55"), (".55", c["violet"], ".28"), ("1", c["pink"], ".08")])
    body += rect(x0, rule_y, x1 - x0, 1.5, "url(#headRule)", .75)
    body += f'<rect class="blip" x="{blip_x}" y="{rule_y - .25}" width="{blip_w}" height="2" rx="1" fill="url(#blipInk)"/>'
    dx = x1 - blip_x - blip_w
    css = _pulse_css(dx)
    title = f"{sec['no']} · {sec['ar']} · {sec['en']} / {sec['command']}"
    desc = f"{sec['no']} · {sec['ar']} ({sec['en']}) — {sec['command']} · {sec['meta']}"
    return document(w, h, title, desc, c, defs, body, css=css, base_css="", rx=14, intrinsic=True)


def now_strip(c, theme, compact):
    """The NOW line: a live ticker in English and Arabic, driven entirely by config.json."""
    now = CFG["now"]
    w, h = (440, 84) if compact else (900, 64)
    defs = ""
    body = ""
    defs += gradient_stops(c, "nowInk", x1=32 if compact else 38, x2=64 if compact else 76)
    if compact:
        body += f'<circle cx="20" cy="20" r="3.2" fill="{c["mint"]}"/>'
        body += f'<circle class="pulse" cx="20" cy="20" r="3.2" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
        body += text(32, 24, now["label_en"], 11.4, "url(#nowInk)", weight=800, spacing=1.3, family=MONO)
        body += arabic(70, 24, now["label_ar"], 11.6, c["muted"], weight=600, anchor="end")
        body += text(422, 24, f"UPDATED {now['updated']}", 8.4, c["dim"], weight=600, anchor="end",
                     spacing=1.0, family=MONO)
        body += text(20, 46, now["en"], 12.2, c["fg"], weight=600)
        body += arabic(20, 66, now["ar"], 13.4, c["muted"], weight=500, anchor="end")
    else:
        body += f'<circle cx="26" cy="31" r="3.4" fill="{c["mint"]}"/>'
        body += f'<circle class="pulse" cx="26" cy="31" r="3.4" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
        body += text(38, 29, now["label_en"], 12, "url(#nowInk)", weight=800, spacing=1.4, family=MONO)
        body += arabic(38, 45, now["label_ar"], 11.8, c["muted"], weight=600, anchor="end")
        body += f'<rect x="86" y="15" width="1" height="34" fill="{c["line2"]}" fill-opacity=".7"/>'
        body += text(102, 28, now["en"], 13, c["fg"], weight=600)
        body += arabic(102, 46, now["ar"], 13.6, c["muted"], weight=500, anchor="end")
        body += text(878, 28, f"UPDATED {now['updated']}", 9.3, c["dim"], weight=600, anchor="end",
                     spacing=1.1, family=MONO)
        body += text(878, 46, f"REPO · {now['repo']}", 9.3, c["dim"], weight=600, anchor="end",
                     spacing=1.1, family=MONO)
    css = (
        ".pulse{animation:pulse 3.2s ease-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes pulse{0%{opacity:.95;transform:scale(1)}70%{opacity:.2;transform:scale(2.4)}100%{opacity:0;transform:scale(2.4)}}"
        "@media(prefers-reduced-motion:reduce){.pulse{animation:none;opacity:.8}}"
    )
    title = f"{now['label_en']} · {now['label_ar']} — {now['en']}"
    desc = (
        f"{now['label_en']} ({now['label_ar']}): {now['en']} / {now['ar']} — "
        f"updated {now['updated']}, repository {now['repo']}."
    )
    return document(w, h, title, desc, c, defs, body, css=css, base_css="", rx=14, intrinsic=True)


def render(theme):
    c = THEMES[theme]
    outputs = {
        "readme-about-compact": about(c, theme, True),
        "readme-about": about(c, theme, False),
        "readme-stack-compact": stack(c, theme, True),
        "readme-stack": stack(c, theme, False),
        "readme-now": now_strip(c, theme, False),
        "readme-now-compact": now_strip(c, theme, True),
    }
    for sec in CFG["sections"]:
        sid = sec["id"]
        outputs[f"readme-head-{sid}"] = section_strip(c, theme, sec, False)
        outputs[f"readme-head-{sid}-compact"] = section_strip(c, theme, sec, True)
        if sid in ("activity", "projects"):
            # Compact aliases kept so older embeds of the previous section headers keep resolving.
            outputs[f"readme-{sid}"] = outputs[f"readme-head-{sid}-compact"]
    return outputs


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        for name, content in render(theme).items():
            write_asset(OUT / f"{name}-{theme}.svg", content)
            print(f"wrote {name}-{theme}.svg ({len(content)} chars)")
