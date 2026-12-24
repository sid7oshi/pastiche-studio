#!/usr/bin/env bash
# Pastiche Studio: one-shot setup on a fresh Mac (Apple silicon). Safe to re-run.
#   git clone --recurse-submodules --shallow-submodules git@github.com:<you>/pastiche-studio.git && cd pastiche-studio && bash scripts/setup.sh
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
cd "$R"
say() { printf '\033[1;33m▸ %s\033[0m\n' "$*"; }

say "Homebrew tools (ffmpeg, uv, node, gh)"
for f in ffmpeg uv node gh; do command -v "$f" >/dev/null || brew install "$f"; done

say "Submodules (third-party skills + Premiere connector, pinned)"
git submodule update --init --depth 1

say "Python toolkit (tools/.venv, Python 3.12)"
(cd tools && uv sync --group dev)

say "Premiere connector build + CEP panel (with our auto-start patch)"
if ! grep -q "auto-start (claude editor)" vendor/premiere-mcp/cep-plugin/bridge-cep.js; then
  git -C vendor/premiere-mcp apply "$R/scripts/patches/premiere-mcp-autostart.patch"
fi
if [ ! -f vendor/premiere-mcp/dist/index.js ]; then
  (cd vendor/premiere-mcp && npm install && npm run build)
fi
[ -d "$HOME/Library/Application Support/Adobe/CEP/extensions/MCPBridgeCEP" ] || (cd vendor/premiere-mcp && npm run setup:mac)

say "Blender MCP addon"
DISABLE_TELEMETRY=true uvx mcp-for-blender install-addon
BL=/Applications/Blender.app/Contents/MacOS/Blender
[ -x "$BL" ] && "$BL" -b --python-expr "import bpy,addon_utils; addon_utils.enable('blender_mcp', default_set=True, persistent=True); bpy.ops.wm.save_userpref()" >/dev/null 2>&1 || true

say "MCP servers (project-local scope)"
AE_APP=$(ls -d "/Applications/Adobe After Effects "*/"Adobe After Effects "*.app 2>/dev/null | sort | tail -1 || true)
claude mcp remove -s local premiere-pro >/dev/null 2>&1 || true
claude mcp remove -s local aftereffects >/dev/null 2>&1 || true
claude mcp remove -s local blender >/dev/null 2>&1 || true
claude mcp add -s local premiere-pro -e PREMIERE_TEMP_DIR=/tmp/premiere-mcp-bridge -e PREMIERE_MCP_TELEMETRY=0 \
  -- /opt/homebrew/bin/node "$R/vendor/premiere-mcp/dist/index.js"
claude mcp add -s local aftereffects -e PATH=/opt/homebrew/bin:/usr/bin:/bin -e "AE_MCP_EXE=$AE_APP" \
  -- /opt/homebrew/bin/npx -y @kumoproductions/mcp-aftereffects@0.3.2
claude mcp add -s local blender -e DISABLE_TELEMETRY=true -- /opt/homebrew/bin/uvx mcp-for-blender

say "Global /pastiche skill link + 'pastiche' shell launcher"
mkdir -p "$HOME/.claude/skills"
ln -sfn "$R/.claude/skills/pastiche" "$HOME/.claude/skills/pastiche"
bash "$R/scripts/link_skills.sh"
if ! grep -q "# >>> pastiche studio >>>" "$HOME/.zshrc" 2>/dev/null; then
  cat >> "$HOME/.zshrc" <<ZRC

# >>> pastiche studio >>>
export PASTICHE_HOME="$R"
pastiche() {            # 'pastiche' opens the editor; 'pastiche <cmd>' runs the toolkit (study, sfx, doctor, ...)
  if [ \$# -eq 0 ]; then cd "\$PASTICHE_HOME" && claude; else "\$PASTICHE_HOME/tools/.venv/bin/pastiche" "\$@"; fi
}
# <<< pastiche studio <<<
ZRC
fi

say "Indexes"
tools/.venv/bin/pastiche vendor-index
tools/.venv/bin/pastiche sfx-index || true

say "Doctor"
tools/.venv/bin/pastiche doctor || true
echo
echo "Manual, once:  After Effects > Settings > Scripting & Expressions > 'Allow Scripts to Write Files and Access Network' ON"
echo "               Premiere > Window > Extensions > MCP Bridge (CEP)   ·   Blender opens with the MCP server running"
