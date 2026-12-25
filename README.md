# Cinnamon Panel Notes (Panelanteckningar)

**Version 0.1.1.** En fristående Cinnamon-applet med en kompakt panelmeny, sökning och egen GTK4-redigerare. Avsedd för Linux Mint Cinnamon, inklusive Wayland. Panelmeny, Gnote-import och anteckningsfunktioner har bekräftats fungera i en användares Cinnamon 6.8.7/Wayland-session.

Ingen Gnote, Tomboy, Sticky eller Xed behövs.

## Installera

```bash
sudo apt install git python3 python3-gi gir1.2-gtk-4.0
git clone https://github.com/stelin66/cinnamon-panel-notes.git
cd cinnamon-panel-notes
bash install.sh
```

Högerklicka i Cinnamon-panelen → **Applets/Panelprogram** → **Panelanteckningar** → **Lägg till**. Logga ut/in vid behov (använd inte Alt+F2/r i Wayland-session).

## Uppdatera

I den klonade projektmappen:

```bash
git pull
bash install.sh
gdbus call --session --dest org.Cinnamon --object-path /org/Cinnamon --method org.Cinnamon.ReloadXlet panel-notes@local APPLET
```

Omladdningen gäller bara Panelanteckningar, inte hela Cinnamon. Installationen sparar appletkopior i `~/.local/share/panel-notes-applet-backups/` och flyttar äldre dubbletter dit automatiskt. Dina anteckningar påverkas inte. Stäng och öppna Panelprogram om listan fortfarande visar tidigare kopior.

Se [CHANGELOG.md](CHANGELOG.md) för versionshistorik.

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

Lagringen/importen har fem enhetstester. En användare har verifierat panelmenyn, importen och anteckningsfunktionerna på Cinnamon 6.8.7 med Wayland. Andra Cinnamon-versioner och skrivbordsteman är inte systematiskt testade. Vid fel kan du köra:

```bash
/usr/bin/python3 ~/.local/share/cinnamon/applets/panel-notes@local/editor.py new
```

Licens: MIT, se [LICENSE](LICENSE).