# Minesweeper

A Windows-style mine field. The name stays Minesweeper. Tiles, the LED counter, the face button, the flag, and the mine are original drawings in that desktop style. The smiley still starts a new game at any time, including after a win or a loss.

## Field

| Game | Columns | Rows | Mines |
| --- | --- | --- | --- |
| Beginner | 9 | 9 | 10 |
| Intermediate | 16 | 16 | 40 |
| Expert | 30 | 16 | 99 |
| Custom | 9–40 | 9–24 | 1 up to one less than the number of cells |

The first reveal is never a mine. The clock starts on that click and stops at 999, or when the game ends. The counter is mines minus flags, and it may go negative.

## Play

- Left button: the covered tile sinks while the button is held, and the face looks surprised. Release on that tile reveals it. Release off the tile does nothing.
- A zero opens its neighbors. Numbers use the usual colors: blue, green, red, navy, maroon, teal, black, gray. Color off draws every number black.
- Right button cycles a covered tile: flag, then a question mark if Marks is on, then clear.
- Middle button, or both buttons, on a revealed number chords: if the adjacent flags equal the number, the other neighbors open. A wrong chord loses.
- A mine ends the game. That cell is red. Every mine is shown. A flag on a safe cell is crossed out. Flags on real mines stay.
- Clearing every safe cell wins. Remaining mines are flagged. The face puts on sunglasses. A best time is kept per Beginner, Intermediate, and Expert when the new time is lower. Custom games are not recorded.

## Face button

The button sits between the two LED counters. Mouse down sinks it. Mouse up inside it deals the same size again and resets the clock and the counter. F2 and Game > New do the same. Moods: smile while playing, open mouth while a tile is held, sunglasses on a win, X eyes on a loss.

## Window

Gray desktop, beveled counter tray, beveled field. Unopened tiles are raised. Opened tiles are flat with a hairline grid. The menu is only Game and Help.

Game: New, Beginner, Intermediate, Expert, Custom…, Marks (?), Color, Sound, Best Times…, Exit.

Help: About Minesweeper.

Sound plays a short tone on a win and on a mine. It can be turned off.

## Save

`$XDG_CONFIG_HOME/classicgames/minesweeper/settings.json` (default `~/.config/classicgames/minesweeper`) and `%APPDATA%\Zwiegnet\ClassicGames\minesweeper\settings.json` store the difficulty, custom size, marks, color, sound, and best times. The board itself is not saved.
