# SIGNAL / Squares

**README.md** is the GitHub version: accessible Markdown, real links, and script-free SVG images that assemble, hold, clear, and rebuild. Light and dark palettes follow the viewer’s color preference. Reduced motion displays a static version.

**signal-preview.html** is a self-contained HTML file. Download it and open it in a browser. “Play cinematic” adds a short camera/scroll sequence and finishes by showing both themes. Preview also works offline. Those browser effects are intentionally not required by the README.

## Update the public calendar

Use Python 3, without additional packages:

```sh
python scripts/signal-squares.py           # rebuild from the stored snapshot
python scripts/signal-squares.py --refresh # refresh from the public GitHub calendar
```

Check the date shown on the images before committing the updated `assets/squares/` files. Then run `python scripts/build-preview.py` to refresh the self-contained preview. If GitHub returns an incomplete or unexpected calendar, refresh stops before replacing the snapshot. The snapshot measures activity days, not private work, total commits or follower counts. The red portrait tiles are derived from Muhammad's public portfolio avatar. The original SIGNAL/contribution-snake files are retained in the repository.

This repository is a separate profile showcase, not the special same-name README that GitHub renders on the account overview.
