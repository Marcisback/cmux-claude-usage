#!/bin/bash
# Claude Code statusLine command. Prints NOTHING, so the statusline stays as it was (empty).
# It saves the official statusline JSON Claude Code passes on stdin, then refreshes the
# cmux "claude-usage" sidebar from its rate_limits in the background.
OUT="$HOME/.claude/state/statusline.json"
mkdir -p "${OUT%/*}"
cat > "$OUT.tmp.$$" && mv -f "$OUT.tmp.$$" "$OUT"
( python3 -I "$HOME/.claude/scripts/usage-sidebar.py" >/dev/null 2>&1 & )
