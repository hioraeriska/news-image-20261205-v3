# The World — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![Rank](https://make.fun/badge/news-image-20261205/hioraeriska/news-image-20261205-v3/rank.svg)](https://make.fun/c/news-image-20261205)
[![Reward](https://make.fun/badge/news-image-20261205/hioraeriska/news-image-20261205-v3/reward.svg)](https://make.fun/c/news-image-20261205)

One image summing up the world's news of **Saturday 5 December 2026**:
30 sourced stories across 6 continents — 12 main stories with
illustrations, WHY IT MATTERS on every one, a UTC timeline, a 6-stat
strip, a pinned world map, 18 more briefs, and a DATE CHECK strip that
names the big stories left out because they happened on 4 December
(Bolton's sentence, the F-16 down off Iran, the Kyiv Friday hit, the
Papua toll) instead of 5 December.

## How it is built

`draw.py` renders `assets/entry.png` (1024x1024, original flat
editorial vector art drawn with Pillow, DejaVu fonts). `main.py`
is the entrypoint: it copies `assets/entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (stdlib only, no network,
deterministic — two runs produce byte-identical output).

## License

MIT — see [LICENSE](LICENSE).
