# The World in One Day — Sunday 29 November 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/mohere747-ui/makefun-news1129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard)
[![reward](https://make.fun/badge/news-image-20261129/mohere747-ui/makefun-news1129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A single editorial broadsheet summing up the world news of **Sunday 29 November 2026**: the day's date, a one-line deck of the three lead stories, six key numbers, three drawn lead cards, eight secondary stories, a pin map of where it happened, and an indexed list of all 38 sourced stories. Disputed claims are attributed (`Russia says`, `officials say`, `MSF says`); nothing speculative is stated as fact.

`render.py` draws the page at 1600x1200 with a clean cream/ink/red/blue/green/gold palette, then resizes it uniformly to 1024x768 and centres it on a fresh 1024x1024 cream canvas. It includes a `fit_text()` shrink-to-fit helper and a text-box containment/collision checker that prints `VERIFY: OK` when the layout is clean. Pillow is the only non-standard dependency.

## Run

```
python3 render.py
```

This writes `entry.png` (1024x1024 PNG, under 1 MiB) into the repository directory. To write somewhere else, set `MAKEFUN_OUTPUT_DIR`:

```
MAKEFUN_OUTPUT_DIR=/output python3 render.py
```

The program is deterministic: repeated runs produce identical bytes.
