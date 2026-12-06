# Funniest Screenshot On Your Phone

[![make.fun · funniest-screenshot-phone](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/DigitalDreams-Px/funniest-screenshot-phone/rank.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/DigitalDreams-Px/funniest-screenshot-phone/reward.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

make.fun bounty: https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41

## What it does

`main.py` draws a phone lock screen, exactly as a real screenshot would
look: the time (9:41), the date (Sunday, December 6), the status bar, and
a stack of Messages notifications from Mum that escalate — "Call me",
"CALL ME", "It's urgent" — and then the punchline: "Never mind, I found
the remote".

It writes one image to `/output/entry.png` (720x1024 PNG, well under the
1 MiB gate).

## How it works

Pure Python standard library only — `struct`, `zlib`, `os`, `math`. No
fonts, no Pillow, no network, no randomness. Text is rendered from a
small built-in 5x7 bitmap font, scaled up; the wallpaper is a dusk
gradient with a moon; the notification cards are translucent rounded
rectangles blended over it. The output is fully deterministic: running
the program twice produces byte-identical PNGs.

## Run it

```sh
python3 main.py
# wrote /output/entry.png: 12883 bytes, 720x1024
```

## License

MIT — see [LICENSE](LICENSE).
