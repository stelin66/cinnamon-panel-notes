#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
source_dir="$PWD/panel-notes@local"
target="${XDG_DATA_HOME:-$HOME/.local/share}/cinnamon/applets/panel-notes@local"

if [[ $EUID -eq 0 ]]; then
    echo "Kör som vanlig användare, inte med sudo." >&2
    exit 1
fi
if ! /usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "4.0"); from gi.repository import Gtk' 2>/dev/null; then
    echo "GTK4/PyGObject saknas. Kör först:"
    echo "  sudo apt install python3 python3-gi gir1.2-gtk-4.0"
    exit 1
fi
for file in applet.js metadata.json stylesheet.css editor.py store.py panel-notes-paper-symbolic.svg icon.png; do
    [[ -f "$source_dir/$file" ]] || { echo "Saknad installationsfil: $file" >&2; exit 1; }
done
# Keep backups outside cinnamon/applets: Cinnamon scans every directory there.
backup_root="${XDG_DATA_HOME:-$HOME/.local/share}/panel-notes-applet-backups"
mkdir -p -- "$target" "$backup_root"
for previous in "$target".backup.*; do
    [[ -d "$previous" && ! -L "$previous" ]] || continue
    migrated="$(mktemp -d "$backup_root/legacy.XXXXXX")"
    mv -- "$previous" "$migrated/"
    echo "Flyttade gammal säkerhetskopia till $migrated"
done
if [[ -f "$target/metadata.json" ]]; then
    backup="$(mktemp -d "$backup_root/panel-notes.XXXXXX")"
    cp -a -- "$target/." "$backup/"
    echo "Tidigare appletfiler sparade i $backup"
fi
for file in applet.js metadata.json stylesheet.css editor.py store.py panel-notes-paper-symbolic.svg icon.png; do
    install -m 0644 -- "$source_dir/$file" "$target/$file"
done
printf '\nInstallerad: Panelanteckningar\n'
printf 'Högerklicka på Cinnamon-panelen → Applets → Panelanteckningar → Lägg till.\n'
printf 'Vid uppdatering: kör följande för att ladda om endast appleten:\n'
printf 'gdbus call --session --dest org.Cinnamon --object-path /org/Cinnamon --method org.Cinnamon.ReloadXlet panel-notes@local APPLET\n'
printf 'Dina anteckningar ligger separat och påverkas inte av installationen.\n'