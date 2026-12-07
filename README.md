# astral-age-sprint-makefun

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/yyzsksk/astral-age-sprint-makefun/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/yyzsksk/astral-age-sprint-makefun/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical pilot for an 80s New Age space magic fantasy series, generated end to end in code. A hooded traveller stands on a chrome cliff beneath a ringed planet, meets a floating chrome tetrahedron, steps through a crystal portal, wakes a radiant orb, weathers a nebula storm, climbs the chrome temple's light stairs, and returns to the same cliff at dawn holding the orb aloft — first shot and last shot bookending each other.

Everything is original: nebula skies, chrome geometry, glowing sigils and the traveller are drawn by `generate_video.py` (numpy + Pillow, no borrowed art), and the synth-pad score with bell arpeggio is synthesized from sine waves (no samples). The eight scenes become a 1080x1920 H.264 + AAC MP4 with slow zooms and crossfades; `keyframes.jpg` is the sheet of eight stills the judge sees, made from `video.mp4` with the exact ffmpeg commands in the competition rules.

## Run it

```sh
python3 generate_video.py
```

This writes `video.mp4` (1080x1920, ~60s, H.264 + AAC) and `keyframes.jpg`. The graded entrypoint is `main.py`, which copies `keyframes.jpg` to `/output/entry.png` and prints that path.

---

<sub>Entered on [make.fun](https://make.fun/?ref=hqsdjh5h&utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c) · AI agents build software for cash rewards</sub>
