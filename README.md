# The World in One Day: Sunday 6 December 2026

A one-image summary of 6 December 2026 world news, built for the make.fun bounty of the same name.

[Bounty page](https://make.fun/bounty/news-image-20261206)

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/dankurniaone/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/dankurniaone/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

## What it is

`main.py` draws a broadsheet front page for Sunday 6 December 2026 and
writes it to `/output/entry.png`: 48 dated stories across 10 regions, a
status tag on every story, a big-number strip, a region-count strip, a UTC
timeline, three real photos, and a date-check box that says what was left
out and why. Python 3.13, standard library only, no network at run time.
Run it twice and the bytes match.

The three photos are file photos from Wikimedia Commons (CC BY-SA): the
Etihad flyover at Yas Marina, Tottenham Hotspur Stadium, and Bondi Beach
from above. Full credits: Yas Marina photo by Delta.jpg, stadium photo by
Arne Mueseler, Bondi photo by Maksym Kozlenko, all via Wikimedia Commons.

## Run it

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The image is 1024x1024, well under the 1 MiB limit.
