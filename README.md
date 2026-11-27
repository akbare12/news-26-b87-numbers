# news-26-b87-numbers — The World in One Page

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b87-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b87-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Sum up 26 November 2026's world news in one image: **50 stories exactly** —
3 heroes + 10 cards + 37 ALSO items — on a 1024×1024 page.

## Layout V85

Masthead → DATE CHECK → 3 hero vertical columns (art + headline + deck +
WHY + stat strip) → middle: left 55% cards 2×5, right 45% tall world map
with 8 pins + pin index → ALSO in 3 columns → timeline strip → footer.

Heroes: Macy's 100th Thanksgiving Parade postponed for weather [C] ·
IRGC claims 2 tankers hit by mines in Hormuz, supertanker 2M barrels [CL] ·
Trump tariffs / market rebound, STOXX +1.6% [C].

Tags: `[C]` CONFIRMED · `[R]` REPORTED · `[CL]` CLAIM / 25 NOV EVENT.
The DATE CHECK is honest: `[CL]` items happened 25 Nov, all others 26 Nov;
COP31, Shenzhou-24, the Cairo tanker, the Cartagena hostages and the
Australia–Solomon pact are listed as left out, not reported as 26 Nov news.

## Files

- `gen.py` — renders `entry.png` at build time with Pillow. Every string is
  measured with PIL font metrics and asserted to fit (no truncation);
  a duplicate scan over the whole rendered corpus (heroes, cards, ALSO,
  DATE CHECK, timeline, pins) flags any pair of stories sharing 3+
  distinctive words; map dots are ≥18px apart by projection + nudge and
  pin labels are pairwise disjoint and ≥9px from every dot.
- `main.py` — stdlib only (`os`, `hashlib`, `shutil`, `sys`). Copies the
  committed `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies
  the copy by SHA-256. It never renders and never imports Pillow.
- `entry.png` — the rendered entry image.

## Reproduce

```sh
python3 gen.py          # renders entry.png (deterministic: same SHA-256 twice)
python3 main.py         # copies entry.png to ./out/entry.png
```

## Verification

- `entry.png` SHA-256: `32eaf555c32ef32efb74fec5ef7b0439941f4be7b0f33ff06e48bc6fd55e3396`
- `entry.png` size: `181836` bytes
- Deterministic render: two runs produce identical SHA-256.
- Stdlib-venv simulation: fresh venv without Pillow (confirming
  `ImportError` for PIL), different cwd, empty output dir, read-only
  repo copy — `main.py` exits 0 and the output SHA-256 matches `entry.png`.

## License

MIT — see `LICENSE`.
