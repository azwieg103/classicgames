# Rodent's Revenge

Original recreation of the 1991 Entertainment Pack puzzle: a mouse pushes blocks, traps cats, and eats the cheese they become. Sprites, level plans, and text are original. The layout and rules follow the classic game.

## Fantasy and camera

Top-down pantry. Tan floor tiles, blue brick walls, wooden crates, orange cats, a gray mouse. The window is a desk around the board: menu bar, a status strip with level, score, clock, and lives, then the grid.

## Board

Every level is a **23 by 23** grid.

| Tile | Rule |
| --- | --- |
| Floor | Open. The mouse, cats, and pushed objects cross it. |
| Immovable block | Blue brick. Nothing pushes it. The outer rim of every level is this wall. |
| Movable block | Wooden crate. The mouse pushes one crate at a time into an open floor, onto a trap (the trap springs and the crate stays), or into a sinkhole (the crate fills the hole and both are gone). |
| Cat | Walks toward the mouse. Orthogonal steps only. If every side is a wall, a crate, a trap, a sinkhole, or another cat, the cat turns into cheese on that square. |
| Cheese | The mouse steps on it to eat it. A level is clear only when every cat is cheese and every cheese is eaten. |
| Yarn | Pushes like a crate. A cat that steps on yarn is tangled and skips its next turns. The yarn is used up. |
| Trap | The mouse loses a life if it steps on a trap. A crate pushed onto a trap springs it. A cat that steps on a trap is caught and removed (no cheese). |
| Sinkhole | The mouse loses a life if it steps in. A crate pushed in fills it. A cat that steps in falls and is removed (no cheese). |

The mouse does not pull, and it does not push two crates in one move. Cats do not push.

## Clock, lives, speed

Each level has a clock (70 to 95 seconds). It runs while the level is in play. When it reaches zero, another cat wakes on an open floor square and the clock refills. Speed changes how fast that clock falls and how often cats step:

| Speed | Clock | Cats |
| --- | --- | --- |
| Slow | About half rate | Step less often |
| Normal | Full rate | Step every other mouse move, tighter on later levels |
| Fast | Faster clock | Step almost every mouse move |

V or the Game menu cycles speed. Changing speed restarts the current level and keeps the score and lives.

Lives start at 3, drawn as mice. A cat, a trap, or a sinkhole costs one life and resets the level. At zero lives the game is over. Space starts again at level 1.

## Levels

Fifty levels.

- Level 1, "First pocket," is the teaching trap: a few crates, one cat, no clock pressure. The same pushes always wall the cat in and leave one cheese.
- Levels 2 through 50 are generated rooms in classic style: brick ribs with doorways, clusters of crates, one or more cats, yarn, and, as the number rises, traps and sinkholes. Later rooms add cats (up to seven) and shorten the gap between cat steps. Each level number always builds the same room.

A cleared level waits for Space. Clearing level 50 wins the house. The clear bonus is 200 points plus the seconds left on the clock.

## Scoring

| Event | Points |
| --- | --- |
| Cat turns into cheese | 100 |
| Cheese eaten | 50 |
| Cat falls in a sinkhole or is caught by a trap | 25 |
| Level clear | 200 + seconds left |

## Controls and menus

Arrows or WASD move and push. R restarts the level. Space continues after a clear, a win, or a loss. Esc returns to the launcher.

Game: New game, Restart level, Speed slow / normal / fast, Exit.

Help: How to play, About.

## Save

`$XDG_CONFIG_HOME/classicgames/rodent/settings.json` (default `~/.config/classicgames/rodent`) and `%APPDATA%\Zwiegnet\ClassicGames\rodent\settings.json` store the level index and the speed. Score and lives are for the current sitting.

## Presentation

Sprites are 32-pixel drawings scaled to the cell: mouse with ears, eye, whiskers, nose, tail, and feet, turning to face the last step; striped cat with muzzle and tail; plank crate with nails; blue brick; cheese wedge with holes; wound yarn; a wood-and-wire trap; a dark sinkhole with a brick lip. The floor is a two-tone tile. The clock is a round face with a hand. None of these are a single flat shape standing in for the object.
