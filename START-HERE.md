# SIGNAL / Squares

**README.md** is the GitHub version: accessible Markdown, real links, and script-free SVG images that assemble, hold, clear, and rebuild. Light and dark palettes follow the viewer’s color preference. Reduced motion displays a static version.

**signal-preview.html** is a self-contained HTML file. Download it and open it in a browser. “Play cinematic” adds a short camera/scroll sequence and finishes by showing both themes. Preview also works offline. Those browser effects are intentionally not required by the README.

## Update the public calendar

Use Python 3, without additional packages:

```sh
python scripts/signal-squares.py           # rebuild from the stored snapshot
python scripts/signal-squares.py --refresh --activity-only # refresh from the public GitHub calendar
```

Check the date shown on the images before committing the updated `assets/squares/` files. Then run `python scripts/build-preview.py` to refresh the self-contained preview. If GitHub returns an incomplete or unexpected calendar, refresh stops before replacing the snapshot. The refresh uses the account’s publicly visible GitHub calendar. It requires 365 consecutive UTC days with matching tooltips and levels. The latest day can be partial; visible contributions are not a count of commits or private repository details. The red portrait tiles are derived from Muhammad's public portfolio avatar. The original SIGNAL/contribution-snake files are retained in the repository.

On the same-name public repository, GitHub renders this README on the account overview. The daily workflow only commits refreshed calendar data, the two activity graphics, and their offline preview.
