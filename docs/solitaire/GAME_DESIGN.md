# Solitaire

Klondike, in the layout of the classic Windows card game. The title stays Solitaire. Cards, backs, and the felt are original drawings in that tradition: white faces, red and black ink, double-ended courts, a green table, and a status bar. No vendor card art, no copied back pattern, and no copied points table.

## Rules

One deck, 52 cards. Seven tableau columns. Column n has n cards; the last is face up. The rest of the deck is the stock.

- Tableau builds down, alternating color. A king fills an empty column. A face-up run moves together when the run itself alternates and descends.
- Foundations build up by suit from ace to king. The four slots start empty and show a pale suit mark.
- Draw one or draw three. Click the stock. Drawn cards land on the waste; with draw three they fan so three faces show and only the top one moves. An empty stock recycles the waste. Draw one charges 100 points to recycle. Draw three charges 20. The stock can be recycled without a hard stop.
- Double-click or right-click a playable card sends it to a foundation when the move is legal.
- Drag and drop moves a card or a run. Outline dragging draws the frame only.
- Undo restores the last move, up to 40 deep. Deal, F2, and Game > Deal start a new hand and clear undo.

A win is every card on the foundations. The cards then bounce down the table.

## Scoring

| Mode | Count |
| --- | --- |
| Standard | +10 to a foundation, +5 waste onto the tableau, +5 turning a tableau card up, −15 foundation back to the tableau, recycle −100 (draw 1) or −20 (draw 3). The score does not go below 0. Clearing the table adds 500. |
| Vegas | −52 on the deal. +5 only when a card reaches a foundation. Keep Vegas score carries the total into the next deal. |
| None | The score stays 0. |

Timed play shows minutes and seconds in the status bar. Untimed play shows `--:--`.

## Status bar

A single bar along the bottom, three fixed slots: Score on the left, time in the center, Moves on the right. The slots do not overlap. Game > Options turns the bar off. There is no second row of Draw 1 / Draw 3 / New buttons; those commands live in the menu.

## Cards

Faces are white with a hairline edge.

- Index: rank and a small pip in the top-left, and the same index turned 180 degrees in the bottom-right.
- Pip cards: hearts, diamonds, spades, and clubs on the classic grids (ace through ten). Clubs are three rounded leaves and a stem, wide enough to read as clubs.
- Courts: jack, queen, and king are line figures in the suit ink, drawn once and mirrored so each card is double-ended. The jack wears a soft hat and holds a staff. The queen wears a crown and holds a flower. The king wears a taller crown, a beard, and a sword. Red suits are red ink. Black suits are black ink. They are original figures, not a traced deck.
- Backs: blue, red, or green. Each is an original lattice with a center ring. Game > Deck… saves the choice.

Empty foundations are dark wells with a large pale pip, one suit each, left to right: spades, hearts, diamonds, clubs.

## Table

The cloth is green. Stock at the upper left, waste beside it, foundations at the upper right, seven columns underneath. A card being dragged draws above the piles. The win banner sits under the menu.

## Menus

Game: Deal, Undo, Deck…, Options…, Exit.

Options: Draw one, Draw three, Standard, Vegas, None, Timed game, Status bar, Outline dragging, Keep Vegas score.

Help: About Solitaire.

F2 deals. Z or Backspace undoes.

## Save

`$XDG_CONFIG_HOME/classicgames/solitaire/settings.json` (default `~/.config/classicgames/solitaire`) and `%APPDATA%\Zwiegnet\ClassicGames\solitaire\settings.json` store draw count, back, scoring, timed, status bar, outline dragging, and keep-score. The hand itself is not saved.
