#!/usr/bin/env bash
set -euo pipefail

# Install global agent rules, scripts, and bash completions.

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src_dir="$script_dir/bin"
dest_dir="${HOME}/.local/bin"
completion_src_dir="$script_dir/completions"
completion_dest_dir="${HOME}/.local/share/bash-completion/completions"
rules="$script_dir/global/AGENTS.md"
claude_dir="${HOME}/.claude"
gemini_dir="${HOME}/.gemini"

mkdir -p "$claude_dir" "$gemini_dir" "$dest_dir" "$completion_dest_dir"

for link in "$claude_dir/CLAUDE.md" "$gemini_dir/GEMINI.md"; do
    ln -sfn "$rules" "$link"
    echo "linked: $link -> $rules"
done

for src in "$src_dir"/*; do
    [[ -f "$src" ]] || continue
    chmod +x "$src"
    name="$(basename "$src")"
    dest="$dest_dir/$name"
    # Hard link keeps scripts accessible inside restricted environments while staying in sync.
    if ! ln -f "$src" "$dest" 2>/dev/null; then
        cp -f "$src" "$dest"
    fi
    echo "installed: $dest"
done

for src in "$completion_src_dir"/*; do
    [[ -f "$src" ]] || continue
    name="$(basename "$src")"
    dest="$completion_dest_dir/$name"
    if ! ln -f "$src" "$dest" 2>/dev/null; then
        cp -f "$src" "$dest"
    fi
    echo "installed: $dest"
done
