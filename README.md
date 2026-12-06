# Today's News in One Image — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/ahmed1813544/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/ahmed1813544/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A program that draws a newspaper-style front page summing up the world news
of Sunday 6 December 2026 (UTC) as a single 1024×1024 PNG.

## The page

**Lead story — Strait of Hormuz:** a US Air Force F-16 went down near the
strait and five oil tankers caught fire; Iran said the strait stays closed.
*(Reuters and Associated Press, 6 December 2026)*

**Smaller stories:**

- Gunmen storm the Reko Diq mine camp in Pakistan; eight workers killed.
  *(The Hindu, 6 December 2026)*
- Gambia votes as President Barrow seeks a third term, with results due
  today. *(AP, 6 December 2026)*
- 26 killed in a tunnel fire in Fujian, China. *(Reuters, 6 December 2026)*
- Australia braces for 40°C heat and bushfire risk. *(Reuters, 6 December 2026)*
- The Zaporizhzhia nuclear plant is back on the grid. *(IAEA, 6 December 2026)*

Every story names its real news source and the date 6 December 2026, and
each one is drawn with its own pictorial scene.

## How it works

`main.py` uses only the Python standard library. It draws the page with a
hand-built 5×7 bitmap font and a hand-rolled PNG encoder (no network, no
third-party packages), so the output is fully deterministic.

```sh
python3 main.py        # writes /output/entry.png
```

Run it twice and the two files are byte-identical: 1024×1024 pixels,
25,426 bytes — inside the 1 MiB cap.

## License

MIT — see [LICENSE](LICENSE).
