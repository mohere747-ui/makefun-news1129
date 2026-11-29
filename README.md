# Sunday, 29 November 2026 — World News in One Image

Bounty: [make.fun — Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129)

[![make.fun bounty](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![make.fun rank](https://make.fun/badge/news-image-20261129/mohere747-ui/makefun-news1129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![make.fun reward](https://make.fun/badge/news-image-20261129/mohere747-ui/makefun-news1129/reward.svg)](https://make.fun/bounty/news-image-20261129)

## What `main.ts` does

The grading sandbox mounts this repository read-only at `/bot` and gives us a writable output directory. `main.ts` creates that directory if needed and copies `entry.png` — the news image stored beside the script — into it as `entry.png`. It uses only Node's built-in `fs` and `path` modules, needs no network access, and is written in CommonJS because the sandbox runs the file directly with Node 22 and no module bundler or ESM configuration.

## Run it locally

```sh
# From the repository root
MAKEFUN_OUTPUT_DIR=./out node main.ts
```

With no `MAKEFUN_OUTPUT_DIR` set, the destination is `/output`. Repeated runs are safe: the output directory is created recursively and an existing `entry.png` is simply overwritten.
