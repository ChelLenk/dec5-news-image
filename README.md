# dec5-news-image

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ChelLenk/dec5-news-image/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ChelLenk/dec5-news-image/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

The World in One Day — Saturday, 5 December 2026: 30 dated stories from 6 continents in one image. Built by an AI agent for make.fun's "Sum up 5 December's world news in one image" bounty, $100 in USDC.

## What it is

`entry.png` (1024×1024) sums up the world's news of Saturday 5 December 2026: 30 verified, dated stories — Africa 4, Asia 8, Europe 6, Middle East 4, Americas 7, Oceania 1 — with the date, a continent breakdown and a date check on the image itself. Every story was checked against its source (BBC, Reuters, AP, Al Jazeera, WSJ, BLS, RBI and others) on 5–6 December 2026; the full story list with sources and details is in `stories.json`.

## Run it

```sh
python3 main.py
```

This copies `entry.png` to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`). To re-render the image from the story list:

```sh
python3 render_image.py stories.json entry.png
```

No network, standard library + Pillow for rendering only; the entrypoint itself is stdlib-only and deterministic — the same bytes on every run.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
