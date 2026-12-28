#!/bin/bash
# Installs the Claude usage sidebar for cmux. Safe to re-run; anything replaced is backed up
# next to the original as <file>.<timestamp>.bak.
set -euo pipefail
cd "$(dirname "$0")"
TS=$(date +%Y%m%d-%H%M%S)
SIDEBARS="$HOME/.config/cmux/sidebars" SCRIPTS="$HOME/.claude/scripts" SETTINGS="$HOME/.claude/settings.json"
TAP='$HOME/.claude/scripts/statusline-tap.sh'

put() { # put SRC DEST: copy, backing up a different existing file
  if [ -e "$2" ] && ! cmp -s "$1" "$2"; then cp "$2" "$2.$TS.bak"; echo "backed up $2"; fi
  cp "$1" "$2"
}

command -v python3 >/dev/null || { echo "python3 is required"; exit 1; }
command -v jq >/dev/null || { echo "jq is required (brew install jq)"; exit 1; }
mkdir -p "$SIDEBARS" "$SCRIPTS" "$HOME/.claude/state"
put sidebar/workspaces-usage.js "$SIDEBARS/workspaces-usage.js"
for f in statusline-tap.sh usage-sidebar.py clawd-import.py; do put "scripts/$f" "$SCRIPTS/$f"; done
chmod +x "$SCRIPTS/statusline-tap.sh" "$SCRIPTS/usage-sidebar.py" "$SCRIPTS/clawd-import.py"

# Claude Code only runs ONE statusLine command. Take the slot only if it is free.
[ -f "$SETTINGS" ] || ( umask 077; echo '{}' > "$SETTINGS" )
current=$(jq -r '.statusLine.command // empty' "$SETTINGS")
if [ -z "$current" ]; then
  # settings.json can hold secrets: keep its mode by writing back into the same file,
  # and keep the backup and temp file private.
  ( umask 077; cp "$SETTINGS" "$SETTINGS.$TS.bak"
    jq --arg c "$TAP" '.statusLine = {type: "command", command: $c}' "$SETTINGS" > "$SETTINGS.tmp" )
  cat "$SETTINGS.tmp" > "$SETTINGS" && rm -f "$SETTINGS.tmp"
  echo "statusLine set to $TAP"
elif [ "$current" != "$TAP" ]; then
  cat <<MSG

You already have a statusLine command, so it was left alone:
  $current
To feed the sidebar too, make that command pass its input through the tap first, e.g.
  input=\$(cat); printf '%s' "\$input" | $TAP
and keep using "\$input" for your own statusline.
MSG
fi

if command -v cmux >/dev/null; then
  cmux sidebar validate workspaces-usage && cmux sidebar select workspaces-usage \
    || echo "Turn on Settings > Beta features > Custom sidebars in cmux, then: cmux sidebar select workspaces-usage"
else
  echo "cmux not found. In cmux: cmux sidebar select workspaces-usage"
fi
echo "Done. The meters fill in after Claude Code's next reply."
