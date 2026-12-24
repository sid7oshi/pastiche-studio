#!/usr/bin/env bash
# last30days with Pastiche's safe defaults. Every flag of the engine passes through:
#   scripts/research.sh "ram prices india" --quick --auto-resolve
# Locked off here: browser cookies, Keychain reads, the downloaded native binary, publishing, the GitHub-star prompt.
# Raw output lands in media/research/ (gitignored). Want more sources later? Put keys in ~/.config/last30days/.env.
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
ENGINE="$R/vendor/last30days-skill/skills/last30days/scripts/last30days.py"
PY="$R/tools/.venv/bin/python"
[ -f "$ENGINE" ] || { echo "last30days is missing: git submodule update --init --depth 1 vendor/last30days-skill" >&2; exit 1; }
[ -x "$PY" ] || { echo "python toolkit is missing: bash scripts/setup.sh" >&2; exit 1; }
for a in "$@"; do
  case "$a" in
    setup|--publish|--publish=*|--publish-html|--star-repo) echo "refused: '$a' is off in Pastiche (publishing, logins and starring are Gato's call)" >&2; exit 2 ;;
  esac
done
export PATH="$R/tools/.venv/bin:$PATH"          # yt-dlp lives in the venv
export LAST30DAYS_ENGINE=python                  # never download/execute the prebuilt last30days-core binary
export LAST30DAYS_SKIP_KEYCHAIN=1 LAST30DAYS_NO_STAR_PROMPT=1 LAST30DAYS_AUTO_CAPTURE=off
export FROM_BROWSER=off BROWSER_CONSENT=false REDDIT_BROWSER_CONSENT=false AGENTCOOKIE=off
# The uv Python ships without a CA bundle: without this every source fails TLS and the engine still exits 0 with 0 results.
export SSL_CERT_FILE="${SSL_CERT_FILE:-$("$PY" -c 'import certifi; print(certifi.where())')}"
mkdir -p "$R/media/research"
exec "$PY" "$ENGINE" --save-dir "$R/media/research" --no-browser-cookies "$@"
