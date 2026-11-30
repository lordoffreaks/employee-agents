#!/usr/bin/env bash
# Link the framework's skills into ~/.claude/skills so they work from any folder.
# Re-run after pulling; pass --uninstall to remove the links.
set -euo pipefail

FW="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$DEST"

for skill in "$FW"/skills/*/; do
  name="$(basename "$skill")"
  link="$DEST/$name"
  if [[ "${1:-}" == "--uninstall" ]]; then
    if [[ -L "$link" ]]; then rm "$link"; echo "removed $link"; fi
    continue
  fi
  if [[ -e "$link" && ! -L "$link" ]]; then
    echo "skip $name: $link exists and is not a link" >&2
    continue
  fi
  ln -sfn "${skill%/}" "$link"
  echo "linked $link -> ${skill%/}"
done
