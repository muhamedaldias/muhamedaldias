# SIGNAL / Spectrum

**README.md** is the GitHub version: accessible Markdown, real links, and script-free SVG images in an aurora-glass palette (cyan → blue → violet → pink) with separate dark and light artwork. Motion is built into the SVGs with CSS and SMIL only. Reduced motion displays a static version.

**signal-preview.html** is a self-contained HTML file. Download it and open it in a browser. It plays the same artwork with an animated aurora backdrop, scroll reveals, pointer light, and project-card tilt. “Play cinematic” adds a short camera/scroll sequence and finishes by showing both themes. Preview also works offline. Those browser effects are intentionally not required by the README.

## What is in the artwork

- **Hero** (`hero-*.svg`): the portrait is tinted to the Spectrum palette through twinkling tiles and swept by a light scan; the italic *Muhammad* wordmark flows through the four spectrum colours.
- **About and stack** (`readme-about-*.svg`, `readme-stack-*.svg`): git-log timeline with pulsing commit nodes, and eight glass tiles with original brand marks for JavaScript, TypeScript, React, Vite, Python, Dart, Jupyter and Git. Icon paths come from Simple Icons (CC0 1.0); colours are adjusted per theme for contrast.
- **Activity** (`activity-*.svg`): four stat tiles, monthly active-day LED ladders, and the contribution calendar. A glowing snake follows a computed route through every lit square, one cell at a time, then loops every 12 seconds. The route is recomputed whenever the calendar is refreshed, and the SVG description lists the actual counts.
- **Footer** (`footer-*.svg`): decorative terminal with a travelling wave along a spectrum of squares.

## Update the public calendar

Use Python 3, without additional packages:

```sh
python scripts/signal-squares.py           # rebuild from the stored snapshot
python scripts/signal-squares.py --refresh --activity-only # refresh from the public GitHub calendar
```

Check the date shown on the images before committing the updated `assets/squares/` files. Then run `python scripts/build-preview.py` to refresh the self-contained preview. If GitHub returns an incomplete or unexpected calendar, refresh stops before replacing the snapshot. The refresh uses the account’s publicly visible GitHub calendar. It requires 365 consecutive UTC days with matching tooltips and levels. The latest day can be partial; visible contributions are not a count of commits or private repository details. The portrait in the hero is derived from Muhammad's public portfolio avatar and recoloured with the palette in `scripts/signal_theme.py`; stack brand colours live in `scripts/tech_icons.py`. The original SIGNAL/contribution-snake files are retained in the repository.

Run `python scripts/signal-readme.py` to rebuild the about, stack and section-header cards (deterministic, offline). All generators write UTF-8 with LF line endings so Windows and Linux rebuilds stay byte-identical.

On the same-name public repository, GitHub renders this README on the account overview. The daily workflow only commits refreshed calendar data, the two activity graphics, and their offline preview.
