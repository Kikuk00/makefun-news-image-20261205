[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Kikuk00/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Kikuk00/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![submissions](https://make.fun/badge/news-image-20261205/Kikuk00/makefun-news-image-20261205/submissions.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World Today — Saturday, 5 December 2026

A one-image newspaper front page summing up Saturday 5 December 2026's
world news, for the make.fun bounty
[Sum up 5 December's world news in one image](https://make.fun/c/news-image-20261205).

## The day's stories

- **Lebanon (lead):** a grenade and gunfire wounded three soldiers on
  Beirut's airport road as Hezbollah protests raged; Hezbollah called a
  "Friday of Rage" over an explosives case sent to a special court.
  (Al Jazeera)
- **Russia:** a blast at the Sarov nuclear-weapons research centre killed
  five people; officials said no radiation leaked. (Reuters, AP, WSJ, CNN)
- **India — economy:** the Reserve Bank raised its repo rate by 50 bps to
  6%, the biggest rise since 2022, as inflation passed its 6% limit.
  (RBI, The Hindu BusinessLine)
- **Markets:** Bitcoin slid below $50,000 on mounting encryption-security
  concerns. (Wall Street Journal)
- **United States:** ex-Trump adviser John Bolton was jailed for six months
  for sending classified diary notes to family, and fined $2.25m.
  (CNN, WSJ, AP)
- **Sport — chess:** Gukesh and Sindarov drew Game 9 in 41 moves in Geneva;
  Sindarov leads 5.5–3.5 in the World Chess Championship. (The Hindu)
- **Also today:** four cheetah cubs born at Kuno, India, taking the
  country's cheetah count to 66; 5 December is World Soil Day and
  International Volunteer Day.

All six stories were first reported in the 5 December 2026 news cycle
(early hours UTC / morning editions in Asia). Nothing is invented.

## How it is made

`gen.py` (Python 3.13, standard library only) draws the front page from
scratch: a hand-rolled 5×7 bitmap font, vector drawing primitives and a
minimal PNG encoder (zlib + CRC32). No Pillow, no numpy, no network, no
third-party packages. The output is fully deterministic.

`main.py` (Python 3.13, standard library only) copies the rendered
`entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies the copy by
sha256.

## Reproduce

```sh
python3 gen.py        # regenerates entry.png (1024x1024, < 1 MiB)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Files

- `gen.py` — the drawing program (font, icons, layout, PNG encoder)
- `entry.png` — the rendered front page (1024×1024)
- `main.py` — the entry point: copies `entry.png` to the output dir
- `README.md` — this file
- `LICENSE` — MIT
