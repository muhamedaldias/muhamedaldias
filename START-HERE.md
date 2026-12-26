# SIGNAL / Spectrum

**README.md** is the GitHub version: accessible Markdown, real links, and script-free SVG images in an aurora-glass palette (cyan → blue → violet → pink) with separate dark and light artwork. Every section opens with a unified bilingual strip (number, Arabic title, English command, gradient hairline and a small signal pulse), and personal copy lives in **config.json**. Four photographic **plates** in Projects carry the same spectrum treatment. A four-chapter **signal path** threads the artwork: I **CAPTURE** (About), II **DECODE** (Stack), III **PULSE** (Activity), IV **TRANSMIT** (Projects), each with a Roman stage tag and Arabic-Indic folio.

**signal-preview.html** is a self-contained HTML file. Download it and open it in a browser. It plays the same artwork with an animated aurora backdrop, scroll reveals, pointer light, and project-card tilt. A chapter rail on desktop (a scrollable chapter band on phones) tracks the active chapter, and each section opens with a bilingual editorial beat. “Play cinematic” adds a short camera/scroll sequence paced by the chapter dwells and finishes by showing both themes. The preview also works offline. Those browser effects are intentionally not required by the README.

## What is in the artwork

- **Hero** (`hero-*.svg`): the portrait is tinted to the Spectrum palette through twinkling tiles and swept by a light scan. Real activity is injected into the plate: the 20 × 20 portrait grid doubles as a day grid where each active day lights one spectrum tile, and a readout under the italic *Muhammad* wordmark states active days, contributions, longest streak and snapshot date. Above it sit the bilingual personal line and establishment date; beneath the portrait sit the gradient Arabic name, the italic marginal caption and the Latin name. A bilingual tagline and motto close the card, all driven by `config.json`.
- **NOW strip** (`readme-now-*.svg`): one-line “what is being built now” in English and Arabic, with an updated date, a quiet pulse dot and the repository name. Full-width and compact variants.
- **Section strips** (`readme-head-{about,stack,activity,projects}-*.svg`): the unified section headers, each in full and compact widths. Each strip carries a Roman stage tag (`I · CAPTURE` through `IV · TRANSMIT`) and a four-node signal path: past nodes are filled in their chapter colour, the live node pulses, future nodes stay hollow, and a travelling blip stays inside the current chapter's segment, paced by its dwell time. The bilingual beat that opens the chapter is stored in `<desc>` so it travels with the image. Legacy `readme-activity-*.svg` and `readme-projects-*.svg` remain as compact aliases so old links keep working.
- **About** (`readme-about-*.svg`): git-log timeline with pulsing commit nodes, short hashes and dotted leaders from each subject to its hash, full and compact widths.
- **Stack** (`readme-stack-*.svg`): four spectral layers — Languages, Frameworks, Tools and Cloud — holding twelve tools with original brand marks, an honest usage word (`daily`, `building now`, `learning now`) and a three-bar depth meter. Layers, order and usage come from `config.json`; brand marks come from Simple Icons (CC0 1.0) and colours are adjusted per theme for contrast. The compact width folds the same layers into two columns.
- **Activity** (`activity-*.svg`): a contribution waveform. Four stat tiles report active days, longest streak, peak week and visible contributions; below them a smooth spectrum curve plots one point per day over the public 365-day calendar, backed by a daily rug, month grid and count guides. Numbered milestone chips mark project creation days defined in `config.json`, the longest streak and peak week are highlighted with nested ribbons, a pulsing beacon marks today at the right edge, and a quiet stretch before the first active day is labelled. Everything is computed from the calendar snapshot and stays deterministic for identical data, so the SVG description always lists the actual counts.
- **Plates** (`assets/plates/*.jpg`): four light-weight JPEG field plates — the Arabic Compiler G11 editor, the CulturalDNA landing page, the AstroHealth dashboard and a Ugritic dataset tablet — presented through one matte mount, spectrum bar and maker mark. They live in a two-column table inside Projects in the README and as an offline gallery inside the preview.
- **Footer** (`footer-*.svg`): decorative terminal with a travelling wave along a spectrum of 85 squares whose carrier fades at both edges, a dotted leader in the command row, a transmission log (`I CAPTURE · II DECODE · III PULSE · IV TRANSMIT`) that closes with a mint check, a self-writing gradient signature (*Muhammad Faisal*), a bilingual closing line, and a circular seal with slowly rotating dashes. The signature is an outline set derived from Alex Brush (SIL Open Font License); the readable text lives in the SVG description and in `config.json`.

## One source of truth: `config.json`

All personal copy and facts live in `config.json`: profile labels, tagline and motto (English and Arabic), the personal line (English and Arabic), the NOW line and its auto-refresh rules, the `story` label, the five about log entries, four section strips (each with its Arabic-Indic folio `no_ar`, Roman `roman`, `stage_en`, `stage_ar` and bilingual `beat_en`/`beat_ar`), stack layers and tool usage, activity milestones, four projects, four plates, footer lines, social links and README links. Arabic is rendered as live `<text direction="rtl" lang="ar">` with an Arabic font stack, so it stays selectable and readable to assistive technology; Latin and Arabic run in separate text nodes to avoid bidi mixing.

`scripts/signal_config.py` loads and validates the file, bounding lengths so copy cannot silently overflow the artwork and requiring URLs to be `https://` or `./`. It also checks stack layers, usage values, milestone dates and plate filenames, and enforces that each section's folio, Roman numeral and stage name match its chapter (for example `٠٢`, `II`, `DECODE` for Stack). Check it after any edit:

```sh
python scripts/signal_config.py
```

### Rebuild everything

Use Python 3, without additional packages. All generators write UTF-8 with LF line endings, and rebuilds are byte-identical.

```sh
python scripts/signal-squares.py          # hero, footer and activity SVGs from the stored snapshot
python scripts/signal-readme.py           # about, stack, section strips and NOW strips
python scripts/build-preview.py           # self-contained signal-preview.html (SVGs + plates inline)
python scripts/build-readme.py            # README.md for refs/heads/main
python scripts/build-readme.py --check    # verify README.md matches the generator
```

`signal-squares.py --through YYYY-MM-DD` backfills the snapshot date (used for tests); omit it for normal rebuilds. The hero portrait starts from Muhammad's public portfolio avatar, kept as `assets/squares/portrait-detail.jpg`, and is recoloured inside the generator with the palette in `scripts/signal_theme.py`; stack brand marks and per-theme colours live in `scripts/tech_icons.py`. The four plates are committed JPEGs under `assets/plates/`, graded once from source screenshots or photos (the Arabic Compiler G11 editor, the CulturalDNA landing page, the AstroHealth dashboard and a Ugritic dataset tablet) and embedded, not regenerated, by the generators. The original SIGNAL/contribution-snake files are retained in the repository.

### README pinning and the image digest

`README.md` is generated. Pass a full commit SHA to pin every static image URL — SVGs and plates — to that commit:

```sh
python scripts/build-readme.py --pin <40-character-commit-sha>
```

The daily-refreshed activity charts (`activity-*.svg`) intentionally stay on `refs/heads/main` so the charts keep updating. The `<!-- images: sha256 -->` comment at the top of the README is a digest of all **static** artwork the README embeds (hero, NOW, section strips, about, stack, footer and the four plates); it excludes the activity charts, so the daily refresh does not invalidate the README. Without `--pin`, static images use `refs/heads/main` as well.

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

Check the date shown on the images before committing the updated `assets/squares/` files. The hero portrait grid lights one cell per active day, the waveform and its statistics are recomputed from the refreshed counts, and milestone chips keep their configured dates. If GitHub returns an incomplete or unexpected calendar, refresh stops before replacing the snapshot. The refresh uses the account’s publicly visible GitHub calendar and requires 365 consecutive UTC days with matching tooltips and levels. The latest day can be partial; visible contributions are not a count of commits or private repository details.

The daily workflow only commits refreshed calendar data, the two activity graphics, and their offline preview. Because the README digest excludes activity charts and the README is generated, the daily bot never touches `README.md`.

## Motion and accessibility

Both themes share one palette in `scripts/signal_theme.py`; every text token, gradient stop and tag colour clears WCAG AA (4.5:1) on the dark and light surfaces and on the aurora glow tints, and the preview CSS variables mirror the same values. All SVG animation uses CSS inside the SVG files. With `prefers-reduced-motion: reduce`, the spectrum waves hold still, the portrait tiles, milestone beacon, sheen, strip blips and pulses stop, the footer check loop stops and the signature appears fully written, and the preview shows static content without staggered reveals or the cinematic sequence. SVGs carry `<title>` and `<desc>` text that match the visible counts, milestones, stage and beat copy; the preview keeps labelled sections, a keyboard-focusable chapter rail, keyboard-accessible controls (theme, replay, cinematic, Escape to stop), a two-column gallery that collapses to one column on phones, a masked horizontal chapter band on phones, and visible focus styles.
