# Zwiegnet Reading Adventures: Oz

Original reading game. The journey follows L. Frank Baum's 1900 *The Wonderful Wizard of Oz* (public domain). It does not use the 1939 film's ruby slippers, green-skinned witch, or likenesses, and it does not copy screens or text from Davidson's 1993 *Reading Adventures in Oz*. Silver shoes, a one-eyed Wicked Witch of the West with a golden cap and an umbrella, a bald Wizard from Omaha, and Glinda with red hair and a white gown are the book.

The `oz` command starts this game. Progress is saved per reader.

## Audience and reading levels

Ages about 4 to 9, one sitting of ten to twenty minutes.

| Level | Reader | Chapters | What they practice |
| --- | --- | --- | --- |
| Pre-reader | Hears the story, matches pictures, letters, and rhymes | 6 | Letters, picture words, rhyme, groups, short choices |
| Early reader | Reads the page with support | 8 | Phonics, spelling, word families, synonyms, associations |
| Advanced reader | Reads the page and answers from it | 10 | Synonyms, opposites, inference, comprehension |

Difficulty scales by which chapters appear, which skills are dealt, and how long the story page is. Pre-readers stop at the Kalidahs. Early readers reach the Emerald City. Advanced readers finish with the Witch, the Wizard, Glinda, and home.

## Story arc

The chapters play in book order. A seed changes which activity is dealt on a chapter. It does not skip the plot.

1. **Kansas prairie.** Gray house, gray land, Toto, the cyclone cellar, the house lifted into the wind.
2. **Munchkin land.** The house has stopped the Witch of the East. The silver shoes remain. The Good Witch of the North points to the yellow brick road.
3. **The cornfield.** The Scarecrow wants brains. Dorothy lifts him off the pole.
4. **The forest.** The Tin Woodman is rusted in the rain, axe in the air. An oilcan frees him. He wants a heart.
5. **Deeper woods.** The Cowardly Lion springs out, then asks for courage.
6. **The ravine.** The Woodman chops a tree into a bridge. Kalidahs (heads like tigers, bodies like bears) cannot cross once the tree falls.
7. **The poppy field.** The scent puts the Lion to sleep. The Queen of the Field Mice and her people pull him out on a wagon.
8. **The Emerald City.** The Guardian locks green spectacles on every visitor. The Wizard hides behind a screen and sends them west.
9. **The Witch's castle.** The Wicked Witch of the West has one eye, a golden cap, and an umbrella. A bucket of water melts her. This is not the film witch.
10. **The Wizard, Glinda, and home.** The Wizard is a little old man from Omaha. He stuffs the Scarecrow's head with bran and pins, sews the Woodman a silk heart, and gives the Lion a medal. Glinda says the silver shoes already know the way. Dorothy clicks her heels. The gray prairie is home.

## World map

A map screen shows the ten places on a winding yellow road: prairie, Munchkin land, cornfield, forest, woods, ravine, poppies, Emerald City, the witch's castle, Glinda's palace. Visited places are lit. The current place pulses. The reader can open the map from the Game menu and press Enter to return to the page they left. The map is a progress view, not a free roam that skips activities.

## Core loop

1. Choose a reading level and the friend who carries the bag.
2. Travel to the next place. The scene is on the left, the story page on the right.
3. Read the page. Words that matter are highlighted. Read-aloud walks a highlight through the page and ticks a soft tone for each word. It can be turned off.
4. Complete one activity to earn a story item and put a word in the bag.
5. Repeat until the level's chapter list is finished. The wish screen pays off the friends: brains, heart, courage, and the road home.

## Activities

Eight types. Bag activities are a picture on the scene and a word dropped in the bag. Choice activities are three answers.

| Activity | How it plays | Where it scales |
| --- | --- | --- |
| Vocabulary | Bring the picture that is the word, the group, the synonym, or the association | All levels |
| Rhyming | Bring a word that shares an ending sound | Pre and early |
| Phonics | Bring a word with a named sound pattern | Early |
| Spelling | The prompt spells the word; the reader finds its picture | Early and advanced |
| Sentence completion | Fill the blank from the story | All levels, as a choice |
| Sequencing | Which story event happens first | All levels, as a choice |
| Comprehension | Answer from a sentence on the page | Early and advanced |
| Following directions | Use the story to pick the tool or step that helps | All levels |

A wrong picture or a wrong choice counts as a miss and the friend gives a hint. The right answer advances the chapter.

## Inventory

The word bag holds words earned this journey. Beside it, story items appear as they are earned:

candle, silver shoes, straw hat, oilcan, courage medal, log bridge, mouse wagon, green spectacles, golden cap, silk heart and the way home.

Items are rewards for finishing a chapter. They are not a second currency.

## Companions

The reader picks who carries the bag. Toto travels with Dorothy and is drawn beside her. Each friend has one ability:

- **Dorothy** whispers the first letter of a word that would be accepted.
- **Scarecrow** names the kind of puzzle (a rhyme, a spelling, a comprehension question).
- **Tin Woodman** points the reader back at the story sentence.
- **Cowardly Lion** forgives the first miss on a stop so it does not lower the score.

The friends are drawn as illustrated sprites with idle, walk, talk, and celebrate poses. The Wicked Witch, the Wizard, and Glinda appear in their chapters and on the wish.

## Rewards and scoring

Each accepted word is worth 100. Each miss costs 5, except the Lion's forgiven miss. Clearing the journey adds 50, 80, or 120 for pre, early, and advanced. The wish screen shows the score, the misses, and the skills that were practiced.

## Save, settings, accessibility, audio

Settings live in `$XDG_CONFIG_HOME/classicgames/oz/settings.json` on Linux (default `~/.config/classicgames/oz`) and in `%APPDATA%\Zwiegnet\ClassicGames\oz\settings.json` on Windows.

Saved: phase, level, friend, bag, chapter index, misses, skills, seed, feedback, rewards, read-aloud, large text, sound. A saved play, friend choice, or wish restores on the next launch. A finished wish or a new journey from the title does not trap the reader in an old chapter.

Settings in the Game menu:

- Read aloud on or off
- Large text
- Sound

Keyboard: Enter and Space advance menus, 1–3 pick a level or a choice, 1–4 pick a friend, Enter bags the selected word, Esc leaves, F2 starts over. Spots and choices are large click targets. Large text bumps the story face. The storybook frame keeps the page and the picture separate so a label never sits under a character.

Sound is original tones only: a quiet tick while reading aloud, a bright tone for a right answer, a low tone for a miss. There is no recorded voice and no borrowed audio.

## Menus and UI flow

Game: New journey, World map, Read aloud, Large text, Sound, Exit.

Help: How to play, About.

Flow: illustrated title (Zwiegnet mark, the four friends, the road) → reading level → friend portraits → play (storybook frame, scene, page, bag) → wish. The map opens on top of that flow and returns to the same page.

The play screen is a storybook spread. The left page is the place, with parallax sky, animated props (cyclone, swaying poppies, glowing emeralds), and the party walking. The right page is parchment: place name, activity name, story with one word lit, the friend's hint, the bag, and the items earned. Choice activities use three labeled buttons. Nothing on this screen is a plain geometric stand-in for a character or a place.
