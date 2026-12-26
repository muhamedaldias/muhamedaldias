# SIGNAL / Spectrum

**README.md** is the GitHub version: accessible Markdown, real links, and script-free SVG images in an aurora-glass palette (cyan → blue → violet → pink) with separate dark and light artwork. Every section opens with a unified bilingual strip (number, Arabic title, English command, gradient hairline and a small signal pulse), and personal copy lives in **config.json**.

**signal-preview.html** is a self-contained HTML file. Download it and open it in a browser. It plays the same artwork with an animated aurora backdrop, scroll reveals, pointer light, and project-card tilt. “Play cinematic” adds a short camera/scroll sequence and finishes by showing both themes. The preview also works offline. Those browser effects are intentionally not required by the README.

## What is in the artwork

- **Hero** (`hero-*.svg`): the portrait is tinted to the Spectrum palette through twinkling tiles and swept by a light scan; the italic *Muhammad* wordmark flows through the four spectrum colours. A bilingual tagline, motto and the Arabic name caption sit below it, driven by `config.json`.
- **NOW strip** (`readme-now-*.svg`): one-line “what is being built now” in English and Arabic, with an updated date, a quiet pulse dot and the repository name. Full-width and compact variants.
- **Section strips** (`readme-head-{about,stack,activity,projects}-*.svg`): the unified section headers, each in full and compact widths. Legacy `readme-activity-*.svg` and `readme-projects-*.svg` remain as compact aliases so old links keep working.
- **About and stack** (`readme-about-*.svg`, `readme-stack-*.svg`): git-log timeline with pulsing commit nodes and short hashes, and eight glass tiles with original brand marks for JavaScript, TypeScript, React, Vite, Python, Dart, Jupyter and Git. Icon paths come from Simple Icons (CC0 1.0); colours are adjusted per theme for contrast. Both cards are config-driven and also ship compact widths.
- **Activity** (`activity-*.svg`): four stat tiles, monthly active-day LED ladders, and the contribution calendar. A glowing snake follows a computed route through every lit square, one cell at a time, then loops every 12 seconds. The route is recomputed whenever the calendar is refreshed, and the SVG description lists the actual counts.
- **Footer** (`footer-*.svg`): decorative terminal with a travelling wave along a spectrum of squares, a self-writing gradient signature (*Muhammad Faisal*), a bilingual closing line, and a circular seal with slowly rotating dashes. The signature is an outline set derived from Alex Brush (SIL Open Font License); the readable text lives in the SVG description and in `config.json`.

## One source of truth: `config.json`

All personal copy and facts live in `config.json`: profile labels, tagline and motto (English and Arabic), the NOW line and its auto-refresh rules, the five about log entries, four section strips, four projects, footer lines, social links and README links. Arabic is rendered as live `<text direction="rtl" lang="ar">` with an Arabic font stack, so it stays selectable and readable to assistive technology; Latin and Arabic run in separate text nodes to avoid bidi mixing.

`scripts/signal_config.py` loads and validates the file, bounding lengths so copy cannot silently overflow the artwork and requiring URLs to be `https://` or `./`. Check it after any edit:

```sh
python scripts/signal_config.py
```

### Rebuild everything

Use Python 3, without additional packages. All generators write UTF-8 with LF line endings, and rebuilds are byte-identical.

```sh
python scripts/signal-squares.py          # hero, footer and activity SVGs from the stored snapshot
python scripts/signal-readme.py           # about, stack, section strips and NOW strips
python scripts/build-preview.py           # self-contained signal-preview.html
python scripts/build-readme.py            # README.md for refs/heads/main
python scripts/build-readme.py --check    # verify README.md matches the generator
```

`signal-squares.py --through YYYY-MM-DD` backfills the snapshot date (used for tests); omit it for normal rebuilds. The portrait in the hero is derived from Muhammad's public portfolio avatar and recoloured with the palette in `scripts/signal_theme.py`; stack brand colours live in `scripts/tech_icons.py`. The original SIGNAL/contribution-snake files are retained in the repository.

### README pinning and the image digest

`README.md` is generated. Pass a full commit SHA to pin every static image URL to that commit:

```sh
python scripts/build-readme.py --pin <40-character-commit-sha>
```

The daily-refreshed activity charts (`activity-*.svg`) intentionally stay on `refs/heads/main` so the charts keep updating. The `<!-- images: sha256 -->` comment at the top of the README is a digest of all **static** SVG artwork the README embeds (hero, NOW, section strips, about, stack, footer); it excludes the activity charts, so the daily refresh does not invalidate the README. Without `--pin`, static images use `refs/heads/main` as well.

### Refresh the NOW line

`now.en`, `now.ar`, `now.repo` and `now.updated` can be edited by hand, or derived from recent public GitHub activity:

```sh
python scripts/refresh-now.py             # latest pushed public repo via the gh CLI
python scripts/refresh-now.py --dry-run   # show what would change without writing
python scripts/refresh-now.py --source-json repos.json --today 2026-12-25
```

It skips forks, archived, disabled, private and `now.auto.exclude` repositories, picks the most recently pushed one, uses `now.auto.targets.<repo>` copy when defined or the `{repo}` fallback template otherwise, sets `updated` to today in UTC (override with `--today`), and validates the candidate config before writing. `--source-json` accepts a saved GitHub `/users/{owner}/repos` array.

## Update the public calendar

```sh
python scripts/signal-squares.py --refresh --activity-only # refresh from the public GitHub calendar
python scripts/build-preview.py
```

Check the date shown on the images before committing the updated `assets/squares/` files. If GitHub returns an incomplete or unexpected calendar, refresh stops before replacing the snapshot. The refresh uses the account’s publicly visible GitHub calendar and requires 365 consecutive UTC days with matching tooltips and levels. The latest day can be partial; visible contributions are not a count of commits or private repository details.

The daily workflow only commits refreshed calendar data, the two activity graphics, and their offline preview. Because the README digest excludes activity charts and the README is generated, the daily bot never touches `README.md`.

## Motion and accessibility

All SVG animation uses CSS inside the SVG files. With `prefers-reduced-motion: reduce`, the spectrum waves and pulses hold still, the footer signature appears fully written, the seal stops rotating, and the preview shows static content without the cinematic sequence. SVGs carry `<title>` and `<desc>` text that match the visible counts and copy; the preview keeps labelled sections, keyboard-accessible controls (theme, replay, cinematic, Escape to stop) and visible focus styles.
