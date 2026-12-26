"""Shared SIGNAL / Spectrum palette and SVG helpers for the profile artwork."""

from html import escape

SANS = "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Code',Consolas,'Liberation Mono',Menlo,monospace"
# Live Arabic text stays text (selectable and accessible); GitHub serves SVGs as <img>,
# so the font stack leans on faces shipped with Windows, macOS, Android and Linux.
ARABIC = "'Segoe UI','Noto Sans Arabic','Geeza Pro','Tahoma','Arial',sans-serif"

# Chapter numerals shared by validation, artwork and preview copy.
ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

# Story rhythm shared by the SVG signal path (segment widths and blip duration) and the
# preview cinematic score (chapter dwells): one narrative, one clock.
CHAPTERS = ("about", "stack", "activity", "projects")
CHAPTER_DWELL_MS = {"about": 3000, "stack": 2700, "activity": 3000, "projects": 2900}


def roman_numeral(value):
    """Return the Roman numeral for 1..10 (the profile has at most four chapters)."""
    if not 1 <= int(value) <= len(ROMAN):
        raise ValueError(f"Roman numeral out of range: {value}")
    return ROMAN[int(value) - 1]


def arabic_indic(value):
    """Render ASCII digits as Arabic-Indic digits (٠١٢٣٤٥٦٧٨٩)."""
    return str(value).translate(ARABIC_DIGITS)


# Two palettes of the same system: Midnight Aurora (dark) and Porcelain Dawn (light).
# Every text token and gradient stop clears WCAG AA (4.5:1) on bg0, bg1, plate, plate2,
# gridbg and over each aura glow; light accents and gradients are deliberately deeper
# than decorative fills, and the dark aura stays low enough to keep dim text legible.
THEMES = {
    "dark": {
        "bg0": "#05070f", "bg1": "#0c1430", "plate": "#0f1730", "plate2": "#151f40",
        "line": "#2b3868", "line2": "#3d4e8c",
        "fg": "#eef2ff", "muted": "#97a4d2", "dim": "#8794c4",
        "cyan": "#5ee7ff", "blue": "#6f97ff", "violet": "#a184ff", "pink": "#ff7bcd", "mint": "#6ef2c4",
        "grad": ("#5ee7ff", "#6594ff", "#a68cff", "#ff77c8"),
        "tags": ("#5ee7ff", "#7fa6ff", "#b9a2ff", "#ff8fd4", "#6ef2c4"),
        "cells": ("#131b38", "#20428f", "#3f63e8", "#8a63ff", "#ff6fc8"),
        "track": "#1a2446",
        "gridbg": "#09112a",
        "aura": (".12", ".16", ".14"),
        "edge_a": ".85",
        "dot_op": ".08",
        "portrait": ("#060a1e", "#111b52", "#25399b", "#3c5ddd", "#4f9bff", "#86e2ff", "#f5efff"),
        "portrait_bg": ("#0d1533", "#070b1c"),
        "snake": ("#ff7bcd", "#c77bff", "#9d84ff", "#6f92ff", "#53b9ff", "#4fdcff"),
        "snake_head": "#e9fdff", "snake_stroke": "#9df4ff",
        "snake_glow": "#5ee7ff", "snake_glow_op": ".38",
        "sheen": ".17",
        "sheen_color": "#dff7ff",
        "chip": ("#182447", "#0a1126"),
    },
    "light": {
        "bg0": "#e9edff", "bg1": "#fcfdff", "plate": "#ffffff", "plate2": "#f5f7ff",
        "line": "#d3daf3", "line2": "#b8c5ee",
        "fg": "#111834", "muted": "#46527d", "dim": "#4d5983",
        "cyan": "#04647a", "blue": "#2a4fd0", "violet": "#5f34e3", "pink": "#a8237a", "mint": "#056a53",
        "grad": ("#04647a", "#2a4fd0", "#5f34e3", "#a8237a"),
        "tags": ("#04647a", "#2a4fd0", "#5f34e3", "#a8237a", "#056a53"),
        "cells": ("#e2e8f8", "#a9c5ff", "#6c8dff", "#7b5cff", "#e14fa8"),
        "track": "#e9edfb",
        "gridbg": "#f5f7ff",
        "aura": (".16", ".11", ".10"),
        "edge_a": ".70",
        "dot_op": ".055",
        "portrait": ("#111a4a", "#24347f", "#3f59c9", "#5a7df0", "#55b4ee", "#93e4ff", "#fff1fb"),
        "portrait_bg": ("#eef2ff", "#dfe6ff"),
        "snake": ("#dd4aa5", "#a45cff", "#7c6cff", "#4f7bff", "#249fe8", "#0ba6c6"),
        "snake_head": "#06324f", "snake_stroke": "#7fe3ff",
        "snake_glow": "#0e9fc4", "snake_glow_op": ".20",
        "sheen": ".20",
        "sheen_color": "#7d9bff",
        "chip": ("#1b2a55", "#0b1229"),
    },
}

BASE_CSS = (
    ".build{animation:signal var(--cycle,12.5s) var(--lag,0s) both infinite}"
    ".shimmer{opacity:0;animation:glint 12.5s ease both infinite}"
    "@keyframes signal{0%{opacity:0}4%{opacity:.24}10%,83%{opacity:1}89%{opacity:.18}94%,100%{opacity:0}}"
    "@keyframes glint{0%,4%,18%,77%,100%{opacity:0}8%{opacity:.22}14%{opacity:.1}83%{opacity:.16}}"
    "@media(prefers-reduced-motion:reduce){.build{animation:none;opacity:1}.shimmer{animation:none;opacity:0}}"
)


def text(x, y, value, size, fill, weight=None, anchor=None, spacing=None, family=None, extra=""):
    a = f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}"'
    if weight is not None:
        a += f' font-weight="{weight}"'
    if anchor:
        a += f' text-anchor="{anchor}"'
    if spacing is not None:
        a += f' letter-spacing="{spacing}"'
    if family:
        a += f' font-family="{family}"'
    if extra:
        a += " " + extra
    return a + f">{escape(str(value))}</text>"


def arabic(x, y, value, size, fill, weight=None, anchor=None, extra=""):
    """Right-to-left live Arabic text in the shared Arabic-capable font stack."""
    a = (
        f'<text class="ar" x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
        f'font-family="{ARABIC}" direction="rtl" lang="ar"'
    )
    if weight is not None:
        a += f' font-weight="{weight}"'
    if anchor:
        a += f' text-anchor="{anchor}"'
    if extra:
        a += " " + extra
    return a + f">{escape(str(value))}</text>"


def rect(x, y, w, h, fill, rx=0, extra=""):
    rx_attr = f' rx="{rx}"' if rx else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{rx_attr} fill="{fill}" {extra}/>'


def radial(gid, cx, cy, r, color, alpha):
    return (
        f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="{alpha}"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
    )


def lin(gid, x1, y1, x2, y2, stops, extra=""):
    body = "".join(
        f'<stop offset="{offset}" stop-color="{color}"'
        + (f' stop-opacity="{opacity}"' if opacity is not None else "")
        + "/>"
        for offset, color, opacity in stops
    )
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {extra}>'
        f"{body}</linearGradient>"
    )


def gradient_stops(c, gid=None, x1=0, x2=None, opacity=None):
    """Linear gradient across the four aurora stops, optionally spanning x1..x2."""
    unit = f' gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0"' if x2 is not None else ' x1="0" y1="0" x2="1" y2="0"'
    id_attr = f' id="{gid}"' if gid else ""
    op = "" if opacity is None else f' stop-opacity="{opacity}"'
    stops = "".join(
        f'<stop offset="{i / (len(c["grad"]) - 1):.3f}" stop-color="{color}"{op}/>'
        for i, color in enumerate(c["grad"])
    )
    return f"<linearGradient{id_attr}{unit}>{stops}</linearGradient>"


def backdrop(c, w, h, rx=18, line=True):
    """Aurora glass shell: clipped gradient backdrop, soft colour glows and a gradient edge."""
    a0, a1, a2 = c["aura"]
    defs = (
        f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
        f'<linearGradient id="shell" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="{h}">'
        f'<stop offset="0" stop-color="{c["bg1"]}"/><stop offset="1" stop-color="{c["bg0"]}"/></linearGradient>'
        + radial("glowCyan", w * .04, 0, w * .62, c["cyan"], a0)
        + radial("glowViolet", w * .64, h * .05, w * .55, c["violet"], a1)
        + radial("glowPink", w * 1.0, h * 1.02, w * .58, c["pink"], a2)
        + f'<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.2" cy="1.2" r="1.15" fill="{c["fg"]}" fill-opacity="{c["dot_op"]}"/></pattern>'
        + f'<linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="{h}">'
        f'<stop offset="0" stop-color="{c["cyan"]}" stop-opacity="{c["edge_a"]}"/>'
        f'<stop offset=".5" stop-color="{c["violet"]}" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="{c["pink"]}" stop-opacity="{c["edge_a"]}"/></linearGradient>'
    )
    body = (
        '<g clip-path="url(#clip)">'
        f'<rect width="{w}" height="{h}" fill="url(#shell)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glowCyan)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glowViolet)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glowPink)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#dots)"/>'
        "</g>"
    )
    if line:
        body += (
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx - .75}" '
            'fill="none" stroke="url(#edge)" stroke-width="1.5"/>'
        )
    return defs, body


def document(w, h, title, desc, c, defs, body, css="", base_css=BASE_CSS, rx=18, line=True, intrinsic=False):
    bdefs, shell = backdrop(c, w, h, rx, line)
    style = f"<style>{base_css}{css}</style>" if (base_css or css) else ""
    size = f' width="{w}" height="{h}"' if intrinsic else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}"{size} role="img" aria-labelledby="t d">\n'
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>\n'
        f"<defs>{bdefs}{defs}</defs>{style}\n"
        f'<g font-family="{SANS}">\n{shell}\n{body}\n</g>\n'
        "</svg>\n"
    )


def _hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def lerp_stops(stops, t):
    """Sample a multi-stop colour ramp at t in [0, 1]."""
    t = min(1.0, max(0.0, t))
    pos = t * (len(stops) - 1)
    i = min(len(stops) - 2, int(pos))
    f = pos - i
    a, b = _hex_to_rgb(stops[i]), _hex_to_rgb(stops[i + 1])
    return "#" + "".join(f"{round(a[k] + (b[k] - a[k]) * f):02x}" for k in range(3))


def write_asset(path, content):
    """Write UTF-8 with LF endings on every OS so regenerated art stays byte-identical."""
    path.write_bytes(content.replace("\r\n", "\n").encode("utf-8"))
