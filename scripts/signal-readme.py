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
    CHAPTERS,
    CHAPTER_DWELL_MS,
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
from tech_icons import BRAND, ICONS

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


def leader_width(value, size, mono=False, spacing=0.0, safety=1.06, pad=6.0):
    """Conservative advance-width estimate so dotted leaders never touch their labels."""
    narrow = "iljtfrI1.,:;'!|"
    wide = "mwMW"
    upper = "ABCDEFGHJKLNOPQRSTUVWXYZ"
    units = 0.0
    for ch in value:
        if mono:
            units += 0.62
        elif ch == " ":
            units += 0.29
        elif ch in narrow:
            units += 0.32
        elif ch in wide:
            units += 0.86
        elif ch == "↔":
            units += 1.0
        elif ch in upper:
            units += 0.70
        else:
            units += 0.55
    return round((units * size + spacing * max(0, len(value) - 1)) * safety + pad, 1)


def dotted_leader(x1, x2, y, stroke, width=1.6, gap=4.4):
    """A single dotted leader line (round caps make crisp leader dots)."""
    return (
        f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{stroke}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-dasharray="0.1 {gap}"/>'
    )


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
        sha = sha256(tag.encode()).hexdigest()[:7]
        leader = ""
        if not compact:
            lx1 = round(244 + leader_width(entry["en"], 15.8), 1)
            lx2 = round(w - 28 - leader_width(sha, 11, mono=True, spacing=.6) - 10, 1)
            if lx2 - lx1 >= 18:
                defs += lin(f"leader{i}", lx1, 0, lx2, 0, [("0", col, ".14"), (".45", col, ".5"), ("1", col, ".72")])
                leader = dotted_leader(lx1, lx2, round(ry + 18.4, 1), f"url(#leader{i})")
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
            + leader
            + "".join(
                text(46 if compact else 244, round(ry + (38 if compact else 22.5) + j * 15, 1), line,
                     13.2 if compact else 15.8, c["fg"], weight=500)
                for j, line in enumerate(lines)
            )
            + ("" if compact else text(w - 28, round(ry + 22.5, 1), sha,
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
    title = f"{sec['roman']} · {sec['ar']} · about · git log --graph"
    desc = (
        f"Chapter {sec['roman']} ({sec['stage_en']} / {sec['stage_ar']}). "
        "About panel styled as a git log with dotted leaders to each short commit hash. "
        + "; ".join(f"{entry['tag']} — {entry['en']}" for entry in log)
        + "."
    )
    # wrap body with the glare inside the rounded card clip
    inner = f'<g clip-path="url(#cardClip)">{body}</g>'
    return document(w, h, title, desc, c, defs, inner, css=css, base_css="", rx=16, intrinsic=True)


LAYER_NAMES = {"languages": "LANGUAGES", "frameworks": "FRAMEWORKS", "tools": "TOOLS", "cloud": "CLOUD"}
USAGE_WORD = {"daily": "daily", "building": "building now", "learning": "learning now"}
USAGE_COLOR = {"daily": "mint", "building": "violet", "learning": "pink"}
USAGE_LEVEL = {"daily": 3, "building": 2, "learning": 1}


def stack_row(c, theme, x, y, w, slug, usage, i, compact):
    """One tool inside a spectral layer: brand tile, name, honest usage word and a 3-bar meter."""
    label, dark, light = BRAND[slug]
    brand = dark if theme == "dark" else light
    ucol = c[USAGE_COLOR[usage]]
    level = USAGE_LEVEL[usage]
    if compact:
        row_h, tile, size, tx, ty = 27, 18, 14, x + 10, y + 4.5
        nx, ny, us, udot, utx, uty = x + 33, y + 11.4, 7.1, y + 15.4, x + 38.5, y + 18.6
        bar_w, bar_gap, heights, bottom, edge = 2.4, 2, (5, 7.5, 10), y + 18.5, x + w - 12
        plate_x, plate_w, plate_rx = x + 6, w - 12, 8
    else:
        row_h, tile, size, tx, ty = 30, 22, 16, x + 13, y + 4
        nx, ny, us, udot, utx, uty = x + 42, y + 13.2, 7.8, y + 18.2, x + 48.5, y + 21.6
        bar_w, bar_gap, heights, bottom, edge = 2.8, 2, (6, 9.5, 13), y + 21, x + w - 15
        plate_x, plate_w, plate_rx = x + 8, w - 16, 9
    scale = size / 24
    ix, iy = round(tx + (tile - size) / 2, 2), round(ty + (tile - size) / 2, 2)
    out = f'<g class="tool" style="--i:{i}">'
    out += rect(plate_x, y, plate_w, row_h, c["plate2"], plate_rx,
                f'fill-opacity=".6" stroke="{c["line"]}" stroke-opacity=".75" stroke-width=".8"')
    out += rect(tx, ty, tile, tile, brand, 5 if compact else 6,
                f'fill-opacity=".14" stroke="{brand}" stroke-opacity=".28" stroke-width=".8"')
    out += (
        f'<g transform="translate({ix} {iy}) scale({scale:.4f})">'
        f'<g class="icon" style="--i:{i}"><path d="{ICONS[slug]}" fill="{brand}"/></g></g>'
    )
    out += text(nx, ny, label, 10.2 if compact else 11.4, c["fg"], weight=700, spacing=.1)
    out += rect(utx - 6.4, udot, 3.2, 3.2, ucol, 1)
    out += text(utx, uty, USAGE_WORD[usage], us, c["muted"], weight=700, spacing=.4 if compact else .55, family=MONO)
    meter_x = round(edge - (3 * bar_w + 2 * bar_gap), 1)
    for k, bh in enumerate(heights):
        bx = round(meter_x + k * (bar_w + bar_gap), 1)
        by = round(bottom - bh, 1)
        fill, op = (ucol, ".95") if k < level else (c["line2"], ".42")
        out += rect(bx, by, bar_w, bh, fill, 1.2, f'fill-opacity="{op}"')
    return out + "</g>"


def _layer_head(c, x, top, w, li, layer, accent, compact):
    """Layer header: micro index, layer name, tool count and an accent rule fading to the right."""
    items = next(entry["items"] for entry in CFG["stack"]["layers"] if entry["id"] == layer)
    count = f"{len(items):02d}"
    if compact:
        out = rect(x + 10, top + 11.6, 3.6, 3.6, accent, 1)
        out += text(x + 17.5, top + 15.4, LAYER_NAMES[layer], 10.4, c["fg"], weight=800, spacing=1.15, family=MONO)
        out += text(x + w - 10, top + 15.4, count, 9.8, accent, weight=800, anchor="end", family=MONO)
        return out, top + 21
    out = text(x + 14, top + 22, f"LAYER {li + 1:02d}", 8.4, c["dim"], weight=700, spacing=1.2, family=MONO)
    out += text(x + 14, top + 41, LAYER_NAMES[layer], 13.8, c["fg"], weight=800, spacing=1.4)
    out += text(x + w - 14, top + 41, count, 15, accent, weight=800, anchor="end", family=MONO)
    return out, top + 50


def stack(c, theme, compact):
    w, h = (392, 306) if compact else (900, 260)
    sec = section_cfg(CFG, "stack")
    layers = CFG["stack"]["layers"]
    accents = [c["grad"][i] for i in range(len(layers))]
    defs = ""
    body = ""
    desc_layers = [
        f"{LAYER_NAMES[entry['id']].title()}: "
        + ", ".join(f"{BRAND[it['slug']][0]} ({USAGE_WORD[it['usage']]})" for it in entry["items"])
        for entry in layers
    ]

    def layer_rule(x, cw, li):
        nonlocal defs
        accent = accents[li]
        defs += lin(
            f"layerRule{li}", x + 12, 0, x + cw - 12, 0,
            [("0", accent, ".75"), (".6", accent, ".26"), ("1", accent, "0")],
        )

    def build_card(x, top, cw, ch, group, compact_card):
        nonlocal body
        body += rect(x, top, cw, ch, c["plate"], 14, f'fill-opacity=".86" stroke="{c["line"]}" stroke-width="1"')
        first, last = group[0], group[-1]
        for li in group:
            layer_rule(x, cw, li)
        if not compact_card:  # ghost layer number fills the space under short layers
            body += text(x + cw - 8, top + ch - 9, f"{first + 1:02d}", 62, accents[first], weight=800,
                         anchor="end", spacing=-1.5, family=MONO, extra='fill-opacity=".08"')
        body += rect(round(x + 14, 1), top, round(cw - 28, 1), 2.6, accents[first], 1.3)
        cur, idx = top + 6, 0
        for li in group:
            entry = layers[li]
            head, rule_y = _layer_head(c, x, cur, cw, li, entry["id"], accents[li], compact_card)
            body += head
            rows_start = rule_y + (6 if compact_card else 8)
            step = 29 if compact_card else 33
            for j, item in enumerate(entry["items"]):
                body += stack_row(c, theme, x, rows_start + j * step, cw, item["slug"], item["usage"], idx, compact_card)
                idx += 1
            rows_end = rows_start + (len(entry["items"]) - 1) * step + (27 if compact_card else 30)
            cur = rows_end + 8
        return body

    if compact:
        build_card(14, 12, 178, 282, [0, 1], True)
        build_card(200, 12, 178, 282, [2, 3], True)
    else:
        for li in range(len(layers)):
            build_card(round(18 + li * 218.5, 2), 14, 208.5, 232, [li], False)

    defs, glare = card_chrome(c, defs, w, h)
    body += glare
    css = (
        ".icon{animation:bob 6.4s ease-in-out infinite;animation-delay:calc(var(--i)*.42s)}"
        "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}"
        + CARD_CSS
        + "@media(prefers-reduced-motion:reduce){.icon{animation:none}}"
    )
    title = f"{sec['ar']} · stack · ls ~/stack"
    desc = "Stack in four spectral layers. " + "; ".join(desc_layers) + ". Real brand marks from Simple Icons, with per-theme colours."
    inner = f'<g clip-path="url(#cardClip)">{body}</g>'
    return document(w, h, title, desc, c, defs, inner, css=css, base_css="", rx=16, intrinsic=True)


BLIP_RULE_S = 21.6  # seconds for a blip to cross the whole rule; a chapter sweeps only its own segment


def _pulse_css(dx, blip_dur):
    return (
        ".pulse{animation:pulse 3.2s ease-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes pulse{0%{opacity:.95;transform:scale(1)}70%{opacity:.2;transform:scale(2.4)}100%{opacity:0;transform:scale(2.4)}}"
        f".blip{{animation:blip {blip_dur:.2f}s cubic-bezier(.35,0,.25,1) infinite}}"
        f"@keyframes blip{{0%,14%{{transform:translateX(0);opacity:0}}19%{{opacity:1}}66%{{opacity:.9}}"
        f"82%,100%{{transform:translateX({dx}px);opacity:0}}}}"
        "@media(prefers-reduced-motion:reduce){.pulse,.blip{animation:none}.blip{opacity:0}.pulse{opacity:.8}}"
    )


def _blip_gradient(c, col):
    return (
        '<linearGradient id="blipInk" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{col}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{col}" stop-opacity=".95"/>'
        f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'
    )


def _chapter_segments(x0, x1):
    """Four chapter cells along the hairline; widths follow each chapter's dwell in the story score."""
    weights = [CHAPTER_DWELL_MS[sid] for sid in CHAPTERS]
    total = sum(weights)
    span = x1 - x0
    bounds = [float(x0)]
    acc = 0
    for weight in weights:
        acc += weight
        bounds.append(round(x0 + span * acc / total, 2))
    bounds[-1] = float(x1)
    return [(bounds[i], bounds[i + 1]) for i in range(len(weights))]


def _stage_tag(c, sec, idx, x, y, size, spacing):
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="800" '
        f'letter-spacing="{spacing}" text-anchor="end">'
        f'<tspan fill="{c["grad"][idx]}">{escape(sec["roman"])}</tspan>'
        f'<tspan fill="{c["dim"]}"> · </tspan>'
        f'<tspan fill="{c["fg"]}">{escape(sec["stage_en"])}</tspan></text>'
    )


def _signal_path(c, defs, x0, x1, rule_y, cur, compact):
    """Four-node signal path on the hairline: past nodes filled, current pulses, future hollow."""
    segs = _chapter_segments(x0, x1)
    nodes = [round((a + b) / 2, 2) for a, b in segs]
    cy = round(rule_y + 0.75, 2)
    r = 3.8 if compact else 4.2
    out = ""
    for j, (a, b) in enumerate(segs):
        col = c["grad"][j]
        if j < cur:
            stops = [("0", col, ".80"), ("1", col, ".58")]
        elif j == cur:
            stops = [("0", col, ".66"), ("1", col, ".30")]
        else:
            stops = [("0", col, ".20"), ("1", col, ".10")]
        defs += lin(f"seg{j}", a, 0, b, 0, stops)
        out += rect(a, rule_y, round(b - a, 2), 1.5, f"url(#seg{j})", .75)
    a, b = segs[cur]
    seg_w = round(b - a, 2)
    blip_w = 34 if compact else 46
    pad = 5 if compact else 7
    blip_x = round(a + pad, 2)
    dx = round(max(0.0, seg_w - 2 * pad - blip_w), 2)
    blip_dur = round(BLIP_RULE_S * seg_w / (x1 - x0), 2)
    out += (
        f'<rect class="blip" x="{blip_x}" y="{rule_y - .25}" width="{blip_w}" height="2" rx="1" '
        'fill="url(#blipInk)"/>'
    )
    for j, nx in enumerate(nodes):
        col = c["grad"][j]
        if j < cur:
            out += f'<circle cx="{nx}" cy="{cy}" r="{r - .5}" fill="{col}" fill-opacity=".9"/>'
        elif j == cur:
            out += f'<circle class="pulse" cx="{nx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="1.3"/>'
            out += f'<circle cx="{nx}" cy="{cy}" r="{r}" fill="{col}"/>'
            out += f'<circle cx="{nx}" cy="{cy}" r="{round(r - 2.2, 2)}" fill="{c["bg0"]}" fill-opacity=".82"/>'
        else:
            out += (
                f'<circle cx="{nx}" cy="{cy}" r="{r - .5}" fill="none" stroke="{c["muted"]}" '
                'stroke-opacity=".55" stroke-width="1.3"/>'
            )
    return defs, out, dx, blip_dur


def section_strip(c, theme, sec, compact):
    """Unified bilingual section strip: number, Arabic title, EN command, stage tag and a four-node signal path."""
    w, h = (440, 68) if compact else (900, 66)
    idx = CHAPTERS.index(sec["id"])
    defs = _blip_gradient(c, c["grad"][idx])
    body = ""
    if compact:
        x0, x1, rule_y = 18, 422, 59
        body += mark(c, 18, 18, size=4.0, step=5.0, rx=1.1)
        defs += gradient_stops(c, "noInk", x1=40, x2=66)
        body += text(40, 32, sec["no"], 13.5, "url(#noInk)", weight=800, spacing=.8, family=MONO)
        body += f'<rect x="68" y="15" width="1" height="21" fill="{c["line2"]}" fill-opacity=".8"/>'
        body += arabic(80, 33, sec["ar"], 24, c["fg"], weight=700, anchor="end")
        body += _stage_tag(c, sec, idx, 316, 31, 9.0, 1.0)
        body += text(396, 31, sec["en"], 10.6, c["muted"], weight=800, anchor="end", spacing=1.7, family=MONO)
        body += f'<circle cx="412" cy="27" r="3" fill="{c["mint"]}"/>'
        body += text(18, 51, "$", 11.2, c["cyan"], weight=700, family=MONO)
        body += text(29, 51, sec["command"], 11.2, c["muted"], weight=500, family=MONO)
        body += text(422, 51, sec["meta"], 9.4, c["dim"], weight=700, anchor="end", spacing=1.1, family=MONO)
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
        body += _stage_tag(c, sec, idx, 682, 41, 10.0, 1.2)
        body += text(852, 41, sec["meta"], 10.5, c["dim"], weight=700, anchor="end", spacing=1.3, family=MONO)
        body += f'<circle cx="872" cy="36" r="3.2" fill="{c["mint"]}"/>'
    defs, path, dx, blip_dur = _signal_path(c, defs, x0, x1, rule_y, idx, compact)
    body += path
    css = _pulse_css(dx, blip_dur)
    title = f"{sec['roman']} · {sec['no']} · {sec['ar']} · {sec['en']} / {sec['command']}"
    desc = (
        f"{sec['no']} · {sec['ar']} ({sec['en']} / {sec['command']} · {sec['meta']}) — "
        f"chapter {sec['roman']} of IV, stage {sec['stage_en']} ({sec['stage_ar']}). "
        f"{sec['beat_en']} / {sec['beat_ar']} "
        f"Signal path: node {idx + 1} of 4 is live and its segment carries the travelling pulse."
    )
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
