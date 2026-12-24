#!/usr/bin/env bash
# Make the yt-*, ig-* and last30days skills available in every Claude Code session on this Mac. Safe to re-run.
# Links, not copies: updating the submodule updates the skill. An existing skill or voice file of yours is never overwritten.
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
S="$HOME/.claude/skills"
link() {  # link <target> <link>
  if [ -e "$2" ] && [ ! -L "$2" ]; then echo "kept yours: $2"; return; fi
  if [ -L "$2" ] && [ "$(readlink "$2")" != "$1" ] && [ -e "$2" ]; then echo "kept yours: $2"; return; fi
  mkdir -p "$(dirname "$2")"; ln -sfn "$1" "$2"
}
n=0
for d in "$R"/vendor/youtube-agent-skill/skills/yt-* "$R"/vendor/instagram-agent-skill/skills/ig-* "$R"/vendor/last30days-skill/skills/last30days; do
  [ -f "$d/SKILL.md" ] || { echo "missing: $d (git submodule update --init --depth 1)" >&2; exit 1; }
  link "$d" "$S/$(basename "$d")"; n=$((n+1))
done
link "$R/style/VOICE.md" "$HOME/.claude/youtube/voice.md"      # the packs look for the voice here
link "$R/style/VOICE.md" "$HOME/.claude/instagram/voice.md"
command -v yt-dlp >/dev/null || link "$R/tools/.venv/bin/yt-dlp" "$HOME/.local/bin/yt-dlp"   # last30days needs it for YouTube
echo "$n skills linked into $S"
