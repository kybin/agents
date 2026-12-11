#!/usr/bin/env bash
set -euo pipefail

# Install global agent rules, scripts, and bash completions.

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src_dir="$script_dir/bin"
dest_dir="${HOME}/.local/bin"
completion_src_dir="$script_dir/completions"
completion_dest_dir="${HOME}/.local/share/bash-completion/completions"
gemini_dir="${HOME}/.gemini"

mkdir -p "$gemini_dir" "$dest_dir" "$completion_dest_dir"

ln -sfn "$script_dir/AGENTS.md" "$gemini_dir/GEMINI.md"
echo "linked: $gemini_dir/GEMINI.md -> $script_dir/AGENTS.md"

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
