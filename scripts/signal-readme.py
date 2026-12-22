"""Build static profile sections with matching light/dark SIGNAL palettes."""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets" / "squares"
THEMES = {
    "dark": ("#181410", "#211a15", "#533d30", "#fff6e7", "#cebaa7", "#f3b681"),
    "light": ("#f7ebdd", "#fbf2e7", "#cfb49f", "#342017", "#674d3e", "#884522"),
}
LOG = [
    ("HEAD → SIGNAL", "Contribution squares become the profile itself"),
    ("VISION", "Ugritic sign recognition, on device"),
    ("INTERFACES", "Lumen: layers, masks, and browser-based image editing"),
    ("WORKFLOWS", "Checks and tooling for Arabic ↔ English translation"),
    ("RESEARCH", "CulturalDNA: inspectable taste recommendations"),
]
STACK = ["JavaScript", "TypeScript", "React", "Vite", "Python", "Dart", "Jupyter", "Git"]


def label(x, y, value, color, size=18, weight=500, mono=False, center=False):
    family = "DejaVu Sans Mono, monospace" if mono else "DejaVu Sans, sans-serif"
    anchor = ' text-anchor="middle"' if center else ""
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" font-weight="{weight}"{anchor}>{escape(value)}</text>'


def rect(x, y, w, h, fill, radius=0, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def write(name, theme, w, h, title, graphic):
    source = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
        f"<title>{escape(title)}</title>",
        *graphic,
        "</svg>",
    ]
    (OUT / f"readme-{name}-{theme}.svg").write_text("\n".join(source) + "\n", encoding="utf-8")


def render(theme, color):
    bg, plate, line, ink, muted, accent = color
    frame = lambda w, h: rect(.5, .5, w - 1, h - 1, bg, 12, line)
    name = "Muhammad Faisal Al-Da’is"
    write("name", theme, 520, 60, name, [
        frame(520, 60), rect(20, 26, 9, 9, accent, 1),
        label(43, 39, name, accent, 26, 700),
    ])
    for compact in (False, True):
        w, h = (392, 386) if compact else (900, 275)
        graphics = [
            frame(w, h), rect(19, 20, 9, 9, accent, 1),
            label(40, 33, "about", accent, 22, 700),
            label(124, 32, "git log --graph", muted, 15, 500, True),
            rect(14, 54, w - 28, h - 68, plate, 8, line),
        ]
        first, dy = (84, 60) if compact else (86, 40)
        graphics.append(rect(29, first - 5, 1, 4 * dy, line))
        for i, (tag, description) in enumerate(LOG):
            y = first + i * dy
            graphics.extend([
                rect(26, y - 6, 7, 7, accent, 1),
                label(45, y + 1, tag, accent, 14 if compact else 16, 700, True),
                *[
                    label(45 if compact else 218, y + (21 + j * 16 if compact else 1), row, ink, 14 if compact else 17)
                    for j, row in enumerate(
                        {
                            "RESEARCH": ["CulturalDNA: inspectable taste", "recommendations"],
                            "INTERFACES": ["Lumen: layers, masks, and", "browser-based image editing"],
                            "WORKFLOWS": ["Checks and tooling for Arabic ↔ English", "translation"],
                        }.get(tag, [description]) if compact else [description]
                    )
                ],
            ])
        write("about-compact" if compact else "about", theme, w, h, "about · git log --graph", graphics)

    for compact in (False, True):
        w, h = (392, 148) if compact else (900, 105)
        graphics = [
            frame(w, h), rect(19, 20, 9, 9, accent, 1),
            label(40, 33, "stack", accent, 22, 700),
            label(124, 32, "ls ~/stack", muted, 15, 500, True),
        ]
        cols = 4 if compact else 8
        pitch = (w - 36 + 8) / cols
        for i, technology in enumerate(STACK):
            x, y = 18 + i % cols * pitch, 52 + i // cols * 42
            graphics.extend([
                rect(x, y, pitch - 8, 33, plate, 6, line),
                label(x + (pitch - 8) / 2, y + 22, technology, accent, 12 if compact else 14, 700, True, True),
            ])
        write("stack-compact" if compact else "stack", theme, w, h, "stack · ls ~/stack", graphics)
    for slug, title, qualifier, width in [
        ("activity", "activity", "public contribution calendar", 440),
        ("projects", "projects", "selected work", 330),
    ]:
        write(slug, theme, width, 41, f"{title} · {qualifier}", [
            rect(2, 16, 9, 9, accent, 1),
            label(22, 27, title, accent, 23, 700),
            label(125, 26, qualifier, muted, 16, 500, True),
        ])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for theme, colors in THEMES.items():
        render(theme, colors)
