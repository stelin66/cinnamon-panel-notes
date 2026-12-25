#!/usr/bin/env bash
set -euo pipefail
if [[ $EUID -eq 0 ]]; then
    echo "Kör utan sudo." >&2
    exit 1
fi
target="${XDG_DATA_HOME:-$HOME/.local/share}/cinnamon/applets/panel-notes@local"
echo "Ta först bort Panelanteckningar från Cinnamon-panelen."
read -r -p "Ta bort appletfilerna (anteckningar behålls)? [j/N] " answer
if [[ "$answer" == j || "$answer" == J ]]; then
    for file in applet.js metadata.json stylesheet.css editor.py store.py panel-notes-symbolic.svg panel-notes-edit-symbolic.svg panel-notes-clean-symbolic.svg panel-notes-paper-symbolic.svg panel-notes-depth.svg icon.png; do
        rm -f -- "$target/$file"
    done
    rmdir -- "$target" 2>/dev/null || true
    echo "Appletfiler borttagna. Anteckningarna har inte raderats."
fi