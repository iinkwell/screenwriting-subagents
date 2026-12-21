#!/usr/bin/env bash
# Interactive installer: copy iinkwell screenwriting subagents into Claude Code.
set -euo pipefail
cd "$(dirname "$0")"

echo "Install agents for:"
echo "  1) every project (~/.claude/agents)"
echo "  2) this project only (./.claude/agents in your current folder)"
read -rp "Choose 1 or 2: " scope
case "$scope" in
  1) dest="$HOME/.claude/agents" ;;
  2) read -rp "Path to your project folder: " proj; dest="$proj/.claude/agents" ;;
  *) echo "Cancelled."; exit 1 ;;
esac

cats=(categories/*/)
echo
echo "Departments:"
echo "  0) all departments"
for i in "${!cats[@]}"; do echo "  $((i+1))) $(basename "${cats[$i]}")"; done
read -rp "Choose numbers separated by spaces (0 for all): " picks

mkdir -p "$dest"
selected=()
if [[ " $picks " == *" 0 "* ]]; then selected=("${cats[@]}"); else
  for n in $picks; do selected+=("${cats[$((n-1))]}"); done
fi

count=0
for c in "${selected[@]}"; do
  for f in "$c"*.md; do
    [[ "$(basename "$f")" == "README.md" ]] && continue
    cp "$f" "$dest/"; count=$((count+1))
  done
done
echo "Installed $count agents into $dest"
echo "For the slash commands and file translation, install the iinkwell-screenwriting plugin instead (see README)."
