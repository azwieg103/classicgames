# Zwiegnet Classic Games

Original re-creations of six desktop games, themed for [Zwiegnet](https://zwiegnet.com/). One version ships a Windows zip and an AlmaLinux 10 RPM.

![Zwiegnet](assets/zwiegnet/zwiegnet-lockup.png)

The arch mark in `assets/zwiegnet/` is a vector redraw of the Zwiegnet mark. It is not a copy of the bitmap on zwiegnet.com. Game sprites, cards, tiles, and the pinball table are drawn in code.

| Game | What it is |
| --- | --- |
| Cadet Pinball | Space-cadet style table with flippers, bumpers, and a plunger |
| Minesweeper | Beginner, intermediate, and expert, with flags, a timer, and a counter |
| Solitaire | Klondike, draw 1 or draw 3, drag and drop, scoring, win animation |
| Rodent's Revenge | Push blocks, trap cats, collect cheese, yarn, and traps |
| Zwiegnet Reading Adventures: Oz | DOS-style reading game. `oz` starts it |
| Westward Trail | 1840s wagon journey with a store, pace, rations, rivers, hunting, and a score |

These games are not affiliated with Microsoft, MECC, Davidson & Associates, or MGM. They do not include those publishers' art or binaries. The Oz game follows the public-domain 1900 book by L. Frank Baum (silver shoes, not ruby slippers) and the *structure* of the 1993 reading game: a word bag, shuffled scenes, three reading levels, four companions, and three-word choices. Westward Trail is not The Oregon Trail.

## Screenshots

### Cadet Pinball

![Cadet Pinball](docs/screenshots/pinball.png)

### Minesweeper

![Minesweeper](docs/screenshots/minesweeper.png)

### Solitaire

![Solitaire](docs/screenshots/solitaire.png)

### Rodent's Revenge

![Rodent's Revenge](docs/screenshots/rodent.png)

### Zwiegnet Reading Adventures: Oz

![Zwiegnet Reading Adventures: Oz](docs/screenshots/oz.png)

![Oz title](docs/screenshots/oz-title.png)

![Oz friends](docs/screenshots/oz-friends.png)

![Oz Kansas](docs/screenshots/oz-kansas.png)

![Emerald City](docs/screenshots/oz-emerald.png)

### Westward Trail

![Westward Trail](docs/screenshots/westward.png)

## Play from source

Python 3.9 or newer and pygame are required. DejaVu Sans is used when it is installed.

```bash
python3 -m pip install pygame
PYTHONPATH=src python3 -m classicgames
./bin/oz
```

`classicgames oz` and `./bin/oz` open the reading game directly.

```bash
make test
```

## Windows

Each GitHub Release includes `classicgames-<version>-ZWIEGNET.N.el10-windows-x64.zip` and a setup program, `classicgames-<version>-ZWIEGNET.N.el10-windows-x64-setup.exe`. The zip has `classicgames.exe`, `minesweeper.exe`, `solitaire.exe`, `pinball.exe`, `rodent.exe`, `oz.exe`, and `westward.exe`. The setup program installs those programs and creates a Start Menu shortcut for each searchable name: Minesweeper, Solitaire, Cadet Pinball, Rodent's Revenge, Reading Adventures Oz, and Westward Trail.

## AlmaLinux 10 and Enterprise Linux 10

The RPM is built in an AlmaLinux 10 container. It is noarch and depends on `python3-pygame` from EPEL. Enable EPEL and CRB, then install the release RPM:

```bash
sudo dnf install -y epel-release
sudo crb enable
sudo dnf install ./classicgames-1.6.0-ZWIEGNET.1.el10.noarch.rpm
classicgames
oz
man classicgames
```

The release tag looks like `classicgames-1.6.0-ZWIEGNET.1.el10`. Later builds of the same version increment the ZWIEGNET number (`ZWIEGNET.2.el10`, and so on). The same release also carries the source RPM and the Windows zip.

Vendor and packager are Zwiegnet. There is no warranty.

### Build the RPM locally

On AlmaLinux 10, with EPEL, CRB, `rpm-build`, `python3-pygame`, and `dejavu-sans-fonts` installed:

```bash
sudo dnf install -y epel-release dnf-plugins-core
sudo crb enable
sudo dnf install -y python3 python3-pygame rpm-build dejavu-sans-fonts
RPM_RELEASE=ZWIEGNET.1.el10 bash scripts/build-rpm.sh
```

The RPM and source RPM are written to `dist/`.

## Release automation

A push to `main` runs `.github/workflows/build-rpm.yml`. One job builds and tests the RPM in `almalinux:10`. Another builds the Windows zip. When both succeed and the commit is still the tip of `main`, they are published together as a GitHub Release.

After installation, search the application menu for Minesweeper, Solitaire, Pinball, Space Cadet, Rodent's Revenge, Oz, or Oregon Trail. Each game has its own `.desktop` file and command. Settings are stored per game in `~/.config/classicgames/<game>` on Linux (`$XDG_CONFIG_HOME` when that is set) and in `%APPDATA%\Zwiegnet\ClassicGames\<game>` on Windows.

## Changelog

### 1.6.0

Cadet Pinball is a painted space table: nebula cloth, a ringed planet, skirted bumpers, metal ramps, a spring plunger, and mission lamps. The ball still cannot leave the cabinet except through the drain. The design is in `docs/pinball/GAME_DESIGN.md`.

### 1.5.0

Minesweeper uses a pixel face (smile, surprised, sunglasses, and X eyes), a red flag, and a spiked mine. Holding a covered tile sinks it and the face looks surprised until the button is released. A wrong flag is crossed out after a loss. The smiley, F2, and Game > New still start a new game at any time. The design is in `docs/minesweeper/GAME_DESIGN.md`.

### 1.4.0

Solitaire faces are classic double-ended courts: a jack with a staff, a queen with a flower, and a king with a sword, in red or black ink, with rank and pip indexes at both ends. Deck backs are an original lattice. The design is in `docs/solitaire/GAME_DESIGN.md`. Rodent's Revenge shows the full hint, "eat the cheese," instead of a line cut off at the bottom of the window.

### 1.3.0

Zwiegnet Reading Adventures: Oz now follows the book from the Kansas cyclone to Glinda and home, with a world map, a story page, read-aloud, and eight activity types. The friends, Toto, the Witch, the Wizard, and Glinda are illustrated sprites, and each place is a painted scene. Rodent's Revenge is a 23 by 23 pantry with 50 levels, a clock, lives, yarn, traps, sinkholes, and speed settings. The design notes are in `docs/oz/GAME_DESIGN.md` and `docs/rodent/GAME_DESIGN.md`.

### 1.2.1

Minesweeper's smiley starts a new game, including after a win or loss, and shows the pressed face while the mouse is down. F2 does the same. Every game's menu bar is clickable: Solitaire has Deal, Undo, Deck, and Options; Minesweeper has field size, marks, color, sound, and best times. Cadet Pinball keeps the ball inside the table at every plunger strength. Club pips, the solitaire status bar, and the menu titles are corrected.

### 1.2.0

Each game is its own launcher and desktop entry, so the system menu can find Minesweeper, Solitaire, Cadet Pinball, Rodent's Revenge, Oz, and Westward Trail. The Windows setup program adds a Start Menu shortcut for each. Settings and saved games persist in the per-user config directory.

### 1.1.0

Classic layouts and original high-fidelity art for every game: Windows-style Minesweeper (LED counters, beveled tiles, smiley), Klondike felt and pip cards, a wood-rail Cadet Pinball cabinet with ramps and a mission panel, Entertainment Pack style rodent sprites, painted Oz scenes, and a 1990-style wagon travel screen. Screenshots in this README match this version.

### 1.0.0

First public release of the six games, the AlmaLinux 10 RPM, and the Windows zip.

## License

GNU General Public License v3.0 or later. See [LICENSE](LICENSE).
