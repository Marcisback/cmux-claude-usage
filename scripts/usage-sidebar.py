#!/usr/bin/env python3
"""Refresh the Claude usage block of the cmux "workspaces-usage" left sidebar.

Called by statusline-tap.sh after it saves Claude Code's statusline JSON. cmux sidebars
cannot read files, so the current values are written into the sidebar file, between its
USAGE-BEGIN / USAGE-END markers only; cmux hot-reloads it. Written only when the usage
values change. Countdowns run live off the sidebar's clock.
Source: the official `rate_limits` field of Claude Code's statusline input.
"""
import json, os, re, time

SRC = os.path.expanduser("~/.claude/state/statusline.json")
OUT = os.path.expanduser("~/.config/cmux/sidebars/workspaces-usage.js")
BLOCK = re.compile(r"(// USAGE-BEGIN\n)(.*?)(\n// USAGE-END)", re.S)


def main():
    try:
        rl = json.load(open(SRC)).get("rate_limits") or {}
        page = open(OUT).read()
    except (OSError, ValueError):
        return
    five, week = rl.get("five_hour") or {}, rl.get("seven_day") or {}
    if not (five or week) or not BLOCK.search(page):
        return  # no subscription data yet, or the markers were removed: leave it alone
    vals = (f"five: {round(five.get('used_percentage', 0))}, fiveReset: {int(five.get('resets_at', 0))}, "
            f"week: {round(week.get('used_percentage', 0))}, weekReset: {int(week.get('resets_at', 0))}")
    current = BLOCK.search(page).group(2)
    if vals in current:
        return  # unchanged: no write, no sidebar reload
    line = f'const USAGE = {{ {vals}, updated: "{time.strftime("%H:%M")}" }};'
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        f.write(BLOCK.sub(lambda m: m.group(1) + line + m.group(3), page, count=1))
    os.replace(tmp, OUT)


if __name__ == "__main__":
    main()
