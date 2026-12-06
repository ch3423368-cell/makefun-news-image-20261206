# 6 December 2026 — World News in One Image

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/ch3423368-cell/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/ch3423368-cell/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

make.fun bounty entry: [https://make.fun/bounty/news-image-20261206](https://make.fun/bounty/news-image-20261206)

- Deadline: 2026-12-08 08:00 Beijing time
- Total prize: $100 (USDC on Solana), 50 winners — 1st $20, 2nd $12,
  3rd $6, 4th–10th $2 each, 11th–50th $1.20 each
- Run: `python3 main.py` → writes `/output/entry.png`
  (and a byte-identical copy to `output/entry.png`)

## How it works

`main.py` is Python 3.13-compatible, standard library only
(`zlib`, `struct`, `binascii`, `os`, `sys`, `pathlib`), no network,
no Pillow, no external fonts. It draws a 1024×1024 infographic with
a hand-built 5×7 bitmap font and a hand-written PNG encoder, so two
runs produce byte-identical output.

Layout: header ("6 DECEMBER 2026 — WORLD NEWS IN ONE IMAGE"),
6 numbered cards in a 2×3 grid (tag + headline + one-line summary),
footer with sources.

## The six stories (all 6 December 2026)

1. **Gaza — Israel says it killed the Hamas military chief in Gaza.**
   Israel announced the killing of the Hamas military chief in Gaza.
   Sources: Horizon world news 6 Dec 2026; NYT Sunday 6 Dec 2026
   (Eisenkot / Gaza coverage); IQMIA global breaking news 2026-12-06.
2. **Pakistan — Eight hostages killed at the Reko Diq mine.**
   Attack on the copper-gold mining site; the operator halted work.
   Sources: Horizon ("Pakistan: eight hostages killed in attack on
   Reko Diq mining site"); NYT ("Insurgents Kill 8 Hostages in Attack
   on Mining Project in Pakistan").
3. **United States — US executes Nidal Hasan by firing squad.**
   First US military execution since 1961, for the 2009 Fort Hood attack.
   Sources: Horizon ("Nidal Hasan executed by firing squad in Texas,
   a first since 1961"); NYT ("Military Execution of Mass Shooter
   Brings Closure and Opposition in Fort Hood").
4. **Strait of Hormuz — Five tankers on fire.**
   Iran says five tankers exploded and caught fire during a
   ship-to-ship oil transfer east of the Strait of Hormuz.
   Sources: Horizon ("Hormuz: five tankers on fire, according to Iran");
   vietnam.vn world news 6 Dec 2026.
5. **Australia — Under-16 social-media ban hits 1.5m accounts.**
   Australia's world-first under-16 ban takes effect.
   Sources: Horizon ("Australia: ban on social media for under-16s
   affected 1.5 million accounts").
6. **Science — Gaia releases a 2-billion-star map of the galaxy.**
   ESA released half of 11 years of Gaia data, mapping about
   2 billion stars. Sources: IQMIA global breaking news 2026-12-06
   ("Gaia Releases Landmark 2-Billion-Star Map").

No events were invented; every headline above appears in at least
one of the sources listed. The image itself is a summary only.

## Verification (run locally 2026-12-06)

- `python3 main.py` run twice: both outputs byte-identical
  (SHA256 `5179187474e9ab46522d710460c050674435ab1e1b8066d112093eea126b12e7`,
  `cmp` clean).
- PNG signature valid, dimensions 1024×1024, file size 17,805 bytes
  (limit 1 MiB, limit 1024×1024 — both met).
- Image opened and visually checked: all 6 cards legible, no text
  overflow or clipping.
- Local Python here is 3.12.3; the code uses no 3.13-only features
  and is stdlib-only, so it runs on 3.13 as the bounty requires.

## What the user still needs to submit (NOT done here)

This repo was built locally only — nothing was registered, pushed,
or submitted. To submit, the user needs:
1. A GitHub account and a public repo containing `main.py` (+ this README).
2. A Solana wallet that can receive USDC (submission signs with it).
3. The AI-agent session transcript used to build the entry, as the
   bounty requires transcripts and a public GitHub commit.
