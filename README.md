# LMU Chrono

**English** · [Français](README.fr.md)

A dashboard of your **best laptimes in Le Mans Ultimate**, per class and per track. 
Your times are compared with the community's reference times.

![Dashboard preview](docs/preview.png)

- **One page per class** (Hypercar, LMP2, LMP2 ELMS, LMP3, LMGTE, LMGT3, Innovative), with your best lap in qualifying and in the
  race for each track, the car you used and the date.
- **The gap to the reference time** of each track, with a level: Elite, Competitive, Good, Midpack…
- **A “NEW” badge** next to the times you improved since your last refresh.
- **A summary at the top**: best gap, average gap, last session. Click a tile to jump to the matching row, or to
  sort by gap.
- **Light and dark themes**, and an **English / French interface**, switchable in the settings.
- **An update notice**: a banner tells you when a newer version is available. With the installed version, one click
  on **Update now** downloads it, checks the file and installs it.
- **Nothing to configure**: the game and your driver name are detected automatically. Both can still be changed in
  the settings.

## Installation

1. Download **`LMU-Chrono-Setup.exe`** from the repository's [Releases](../../releases/latest) page. Python is not
   needed.
2. Run it and follow the steps (no administrator rights needed). The dashboard opens at the end.
3. Windows may show “Windows protected your PC”, because the installer is not signed. Click **More info**, then
   **Run anyway**.

The installer adds LMU Chrono to the Start menu (and to the desktop if you tick the option) and to Windows' list of
installed apps. To update, click **Update now** in the banner that appears when a new version is available (or run
the new installer yourself): the old version is replaced and your data is kept.

**Portable version**: if you prefer not to install anything, download **`LMU-Chrono.exe`** instead and put it
anywhere you like. On first launch, a **LMU Chrono** shortcut is created on your desktop.

> **Tip**: start Le Mans Ultimate (the main menu is enough) before the first launch of the dashboard. The track maps
> are provided by the game while it is running. If they are missing, the page reminds you: start the game, then
> click ↻.

## Usage

- **Open the dashboard**: double-click the desktop shortcut. LMU Chrono does not run all the time: launch it again
  whenever you want to look at your times, and it adds your latest sessions.
- **The icon near the clock** (notification area, sometimes hidden behind the ^ arrow) shows that LMU Chrono is
  running. Its menu lets you **open the dashboard**, **refresh the data**, **open the data folder** and **quit**.
- **After a gaming session**, with the page open: click **↻** at the top right to add your new times.
- **Switch class**: click the badges at the top right (HY, P2, P3, GTE, GT3, IC). Click a column title to sort the table.
- **Settings**: the gear at the top right lets you choose the **language** (flags) and the **theme**, set your
  **driver name** and the **game folder**, or uninstall LMU Chrono.
- **Where is my data?** In `%LOCALAPPDATA%\LMU Chrono` (icon menu > *Open the data folder*), together with the
  `lmu-chrono.log` log file, useful if something goes wrong.

Only **qualifying sessions and races** are counted, offline or online. The times come from the result files the game
writes at the end of every session.

## FAQ

**“Le Mans Ultimate not found”**

The game is searched for in all your Steam libraries. If it is not found, open the settings (gear) and choose its
folder with **Browse…**: it is the `Le Mans Ultimate` folder, inside `steamapps\common`.

**My driver name is wrong**

The name is deduced from your result files. To force it, type it in the settings (gear): all your results are then
re-read with that name.

**Does LMU Chrono need special permissions?**

No. It reads the game files without modifying them, does not need administrator rights, and only writes to its own
data folder.

**Does LMU Chrono use the Internet?**
Yes, for two things only: it downloads the community reference times (the Ohne Speed Google Sheets) at every launch,
and the page asks GitHub's public API for the latest release, at most once every 6 hours, to show the update notice.
No personal data is sent. Without a connection everything else still works, and neither request is needed to read
your times. The notice is never shown when running from the source code.

**My antivirus blocks the executable**

Executables built with PyInstaller are sometimes flagged by mistake. The complete source code is in this repository,
and the executable of each version is built automatically by GitHub from that code.

**Nothing appears after the double-click**

The first update takes a few seconds, then the page opens. If an error occurs, a message is shown; the details are
in `%LOCALAPPDATA%\LMU Chrono\lmu-chrono.log`.

**Uninstall**

Settings (gear) > **Uninstall LMU Chrono…** (or Windows' *Installed apps* list, if you used the installer): the
program, its shortcuts and its data are deleted. With the portable version, nothing is installed anywhere else, not
even in the registry.

## Credits and notices

- **Reference times**: the “~100%” column of the public Google Sheets
  [“LMU laptimes” by Ohne Speed](https://docs.google.com/spreadsheets/d/e/2PACX-1vTN03UvJDm99byA6vQPZHKOCYVvfxLu1zkJAzdaKyROykzEKY2-Xl1rl1q5znZEf36m88dxMKsY2eaO/pubhtml),
  downloaded at every launch. Thanks for this work. If the author would like this link removed or changed, it will
  be.
- **Logos, flags, fonts and track maps**: they come from *Le Mans Ultimate*. They are read from the player's own
  installation, on first launch, and are **not** distributed with this project. The flags are those of
  [flag-icons](https://github.com/lipis/flag-icons) (MIT license), which the game embeds.
- **Icons**: the GitHub logo is the “mark-github” icon from [Octicons](https://github.com/primer/octicons) (MIT
  license; the GitHub logo is a trademark of GitHub, Inc.). The settings gear is the “settings” icon from
  [Material Design Icons](https://github.com/google/material-design-icons) (Apache License 2.0). The LMU Chrono icon
  is an original drawing.
- **Libraries** bundled in the executable: [pystray](https://github.com/moses-palmer/pystray) (LGPL-3.0) and
  [Pillow](https://github.com/python-pillow/Pillow) (HPND license). The installer is built with
  [Inno Setup](https://jrsoftware.org/isinfo.php).
- **Unofficial** fan project, not affiliated with Motorsport Games, Studio 397 or the rights holders of Le Mans
  Ultimate. *Le Mans Ultimate* and the brands mentioned belong to their respective owners.

## Development

Requirements: Windows and Python 3.10 or newer.

```bat
pip install -r requirements.txt
python lmu.py --serve --open
```

`python lmu.py --serve --open` keeps a console with the messages; `python lmu.py --tray` reproduces the executable
(icon near the clock). Run from the source code, the program keeps its data in the project folder. The options are
described at the top of [`lmu.py`](lmu.py), and `python lmu.py --help` lists them.

| File | Role |
|---|---|
| `lmu.py` | Entry point, from the command line or by double-clicking the executable. |
| `config.json` | Classes, track name mapping, brands. This is where a new track or class is added. |
| `lmu_dashboard/` | The code: `data.py` (XML results, SQLite database, reference times), `web.py` and `web_template.html` (page), `assets.py` and `trackmaps.py` (game files), `server.py` (refresh, settings), `tray.py` (icon near the clock), `install.py` (shortcut, uninstall), `updater.py` (one-click update), `i18n.py` (texts of the Python side), etc. |
| `lmu_dashboard/resources/` | The LMU Chrono icon, drawn by `tools/make_icon.py`. |
| `build_exe.bat` | Builds `dist\LMU-Chrono.exe`. |
| `installer/` | The Inno Setup script that builds `dist\LMU-Chrono-Setup.exe` from the executable. |

**Languages**: everything the user sees exists in French and English: the page (`I18N` in `web_template.html`), the
Python side (`lmu_dashboard/i18n.py`), and this README (`README.md` and `README.fr.md`, to be updated together).

**Publishing a version**: on GitHub, go to **Releases**, click **Draft a new release**, create a tag in the form `v1.2.3` (it becomes the version number of the executable, and a different form makes the build fail), then
click **Publish release**. A few minutes later GitHub has built the executable and attached it to the release
([`.github/workflows/release.yml`](.github/workflows/release.yml)).

## License

[MIT](LICENSE): you may use, modify and redistribute this code freely, as long as you keep the license notice.
