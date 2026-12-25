# Cinnamon Panel Notes (Panelanteckningar)

**Version 0.1.0 – förhandsversion.** En fristående Cinnamon-applet med en kompakt panelmeny, sökning och egen GTK4-redigerare. Avsedd för Linux Mint Cinnamon (även Wayland), men ännu inte testad i en verklig Mint 27/Wayland-session.

Ingen Gnote, Tomboy, Sticky eller Xed behövs.

## Installera

```bash
sudo apt install python3 python3-gi gir1.2-gtk-4.0
git clone https://github.com/stelin66/cinnamon-panel-notes.git
cd cinnamon-panel-notes
bash install.sh
```

Högerklicka i Cinnamon-panelen → **Applets/Panelprogram** → **Panelanteckningar** → **Lägg till**. Logga ut/in vid behov (använd inte Alt+F2/r i Wayland-session).

## Funktioner

- Klicka på panelikonen för att visa listan över anteckningar. Sökningen omfattar både titlar och innehåll.
- Klicka **Ny anteckning** för att öppna ett nytt GTK4-redigeringsfönster.
- Första raden i texten blir anteckningens titel.
- Texten sparas automatiskt 300 ms efter senaste ändringen och vid normal stängning. Vid skrivfel hålls redigeraren öppen.
- Panelmenyn visar tio anteckningar åt gången med sidknappar.
- Högerklicka på appletikonen → **Importera Gnote-anteckningar…**. Standardkälla är `~/.local/share/gnote`. Originalen ändras inte. Endast vanlig text och titel importeras (ingen formatering).
- Papperskorgsknappen i redigeraren flyttar anteckningen till en återställbar `trash/`-mapp.

## Dina filer

Anteckningarna lagras lokalt i `~/.local/share/panel-notes/notes/` (eller under `XDG_DATA_HOME`). Varje anteckning är en UTF-8-JSON-fil. Papperskorg: `~/.local/share/panel-notes/trash/`. Säkerhetskopiera hela katalogen. Inga nätverksanrop eller molnkonton.

Avinstallera appletfilerna med `bash uninstall.sh` efter att du tagit bort appleten från panelen. Dina anteckningar behålls.

## Utveckling och begränsningar

```bash
python3 -m unittest discover -s tests -v
node --check panel-notes@local/applet.js
bash -n install.sh uninstall.sh
```

Lagringen/importen har fem enhetstester. Visuellt Cinnamon-stöd, Wayland-fönsteraktivering och panelmenyn behöver verklig testning. Vid fel kan du köra:

```bash
/usr/bin/python3 ~/.local/share/cinnamon/applets/panel-notes@local/editor.py new
```

Licens: MIT, se [LICENSE](LICENSE).