# cmux Claude usage sidebar

A retro Claude Code usage panel for the [cmux](https://github.com/manaflow-ai/cmux) left
sidebar. It shows your **5-hour** and **weekly** limits as 20-cell meters with live reset
countdowns, and an animated pixel Clawd who plays a little animation every 25 seconds and
waves when you click him.

<p align="center"><img src="media/demo.gif" width="250" alt="The usage meters filling from orange to red while Clawd plays an animation"></p>
<p align="center"><a href="media/demo.mp4">Watch the mp4</a> (demo values; the real meters show your own usage)</p>

| | | |
|:-:|:-:|:-:|
| <img src="media/chart.png" width="200" alt="Clawd presenting a chart"> | <img src="media/ship.png" width="200" alt="Clawd carrying a SHIP box"> | <img src="media/rain.png" width="200" alt="Clawd under a rain cloud"> |

It is built on cmux's own `workspaces` sidebar template, so the full workspace list
(groups, drag and drop, rename, context menus) is still there, with the usage panel added.

## How it gets the numbers

No tokens, no scraping, no undocumented APIs. Claude Code passes a `rate_limits` field to
its [statusline command](https://docs.claude.com/en/docs/claude-code/statusline).
`statusline-tap.sh` is that command: it saves the JSON and prints nothing, so your
statusline stays empty. `usage-sidebar.py` then writes the numbers into the sidebar file
between its `USAGE-BEGIN` / `USAGE-END` markers, only when they change, and cmux hot-reloads
it. The countdowns tick off the sidebar's own clock.

`rate_limits` is only sent for Claude.ai subscription plans (Pro / Max). On an API key the
meters stay at 0.

## Install

Needs cmux with **Settings > Beta features > Custom sidebars** on, `python3` and `jq`.

```bash
git clone https://github.com/Marcisback/cmux-claude-usage.git
cd cmux-claude-usage && ./install.sh
```

It copies the sidebar to `~/.config/cmux/sidebars/` and the scripts to
`~/.claude/scripts/`, sets Claude Code's `statusLine` if you have none, and selects the
sidebar. Anything it replaces is backed up as `<file>.<timestamp>.bak`.

**Already have a statusline?** The installer leaves it alone and tells you the one line to
add so your script feeds the tap as well.

## Clawd

The sidebar ships with 397 animations. To pick your own set:

```bash
python3 ~/.claude/scripts/clawd-import.py              # a small default set
python3 ~/.claude/scripts/clawd-import.py 055 109 186  # these, by gallery number
python3 ~/.claude/scripts/clawd-import.py all          # everything
```

Browse them at https://khiqwq.github.io/clawd-400/. Tunables are constants at the top of the
Clawd section in the sidebar file (`SLOT` is the seconds between animations).

## Uninstall

`cmux sidebar select` another sidebar, delete `~/.config/cmux/sidebars/workspaces-usage.js`
and the three scripts, and remove `statusLine` from `~/.claude/settings.json`.

## License

GPL-3.0-or-later (the sidebar is derived from cmux's GPL template). Clawd animation frames
are **Clawd 400 by 风花叶, CC BY 4.0**. See [NOTICE.md](NOTICE.md).

Not affiliated with Anthropic or Manaflow.
