"""Zwiegnet Reading Adventures: Oz.

An original reading game in the style of the 1993 DOS title Reading
Adventures in Oz (Davidson): Dorothy and her friends travel Oz collecting
words for the Wizard, who promised a wish. Each play-through shuffles
scenes. Pre-readers, early readers, and advanced readers practice
different skills. Pictures are clicked to make a word, and that word is
moved into the word bag. Some screens ask the reader to choose one word
out of three.

Art, prompts, and sentences are original. The story follows L. Frank
Baum's 1900 book. It does not use the 1939 film's ruby slippers or
likenesses, and it does not copy the 1993 game's screens or text.
"""

from __future__ import annotations

import random

import pygame

from ..classicui import tone
from ..logo import draw_mark
from ..theme import (
    CHROME_H,
    GOLD,
    HEIGHT,
    INK,
    MUTED,
    PRIMARY,
    TEXT,
    WIDTH,
    draw_chrome,
    font,
)
from . import oz_art

LEVELS = {
    "pre": {
        "label": "Pre-reader",
        "blurb": "Letters, picture words, rhymes, and groups.",
        "goal": 6,
        "skills": ("letter", "picture", "rhyme", "category"),
    },
    "early": {
        "label": "Early reader",
        "blurb": "Sounds, word families, synonyms, and associations.",
        "goal": 8,
        "skills": ("phonics", "rhyme", "category", "synonym", "association", "letter", "spelling"),
    },
    "advanced": {
        "label": "Advanced reader",
        "blurb": "Synonyms, opposites, inference, and short reading.",
        "goal": 10,
        "skills": ("synonym", "antonym", "inference", "category", "comprehension", "problem", "spelling"),
    },
}

FRIENDS = ("dorothy", "scarecrow", "woodman", "lion")
FRIEND_NAMES = {
    "dorothy": "Dorothy",
    "scarecrow": "Scarecrow",
    "woodman": "Tin Woodman",
    "lion": "Cowardly Lion",
}

CHAPTER_IDS = (
    "kansas",
    "munchkin",
    "corn",
    "forest",
    "lionwood",
    "kalidah",
    "poppy",
    "gate",
    "witch",
    "south",
)

ACTIVITY_OF = {
    "letter": "vocabulary",
    "picture": "vocabulary",
    "category": "vocabulary",
    "synonym": "vocabulary",
    "antonym": "vocabulary",
    "association": "vocabulary",
    "rhyme": "rhyming",
    "phonics": "phonics",
    "spelling": "spelling",
    "inference": "comprehension",
    "comprehension": "comprehension",
    "problem": "directions",
}

STORIES = {
    "kansas": "The prairie was gray, and the little house was gray. A cyclone spun across the sky. Dorothy held Toto and ran for the cellar, but the wind lifted the house into the air.",
    "munchkin": "The house came down in a bright country. The Witch of the East was gone, and her silver shoes remained. The Good Witch of the North kissed Dorothy and pointed to the yellow brick road.",
    "corn": "In a cornfield a stuffed man hung on a pole. The crows were not afraid of him. He wanted brains, so Dorothy lifted him down and the Scarecrow walked with her.",
    "forest": "Rain had rusted a tin man in the forest. His axe was stuck in the air. Dorothy tipped an oilcan into his joints. The Tin Woodman wanted a heart.",
    "lionwood": "A great lion sprang from the trees, then cried because he was a coward. He asked the Wizard for courage and joined the friends on the road.",
    "kalidah": "The road broke at a ravine. The Tin Woodman chopped a tree for a bridge. Kalidahs, with heads like tigers and bodies like bears, ran behind them until the tree fell.",
    "poppy": "A field of scarlet poppies sent out a sleepy smell. The Lion fell asleep. The Queen of the Field Mice and her people pulled a wagon and carried him out.",
    "gate": "The Guardian of the Gate locked green spectacles on the travelers. Inside the Emerald City everything shone green. The Wizard would not help until the Wicked Witch of the West was gone.",
    "witch": "The Wicked Witch of the West had one eye, a golden cap, and an umbrella. She sent wolves and bees. Dorothy threw a bucket of water, and the Witch melted away.",
    "south": "The Wizard was a little old man from Omaha, a humbug behind a screen. He gave bran and pins, a silk heart, and a medal. Glinda, with red hair and a white gown, said the silver shoes knew the way home.",
}

REWARDS = {
    "kansas": "cellar candle",
    "munchkin": "silver shoes",
    "corn": "straw hat",
    "forest": "oilcan",
    "lionwood": "courage medal",
    "kalidah": "log bridge",
    "poppy": "mouse wagon",
    "gate": "green spectacles",
    "witch": "golden cap",
    "south": "way home",
}

MAP_POS = {
    "kansas": (0.08, 0.72),
    "munchkin": (0.18, 0.48),
    "corn": (0.30, 0.66),
    "forest": (0.40, 0.40),
    "lionwood": (0.50, 0.62),
    "kalidah": (0.60, 0.38),
    "poppy": (0.70, 0.64),
    "gate": (0.80, 0.42),
    "witch": (0.88, 0.68),
    "south": (0.78, 0.22),
}


def _spot(word, box, kind, category, rhyme="", phonics=(), associations=(), synonym_of="", antonym_of="", inference=""):
    return {
        "word": word,
        "box": box,
        "kind": kind,
        "category": category,
        "rhyme": rhyme,
        "phonics": phonics,
        "associations": associations,
        "synonym_of": synonym_of,
        "antonym_of": antonym_of,
        "inference": inference,
    }


SCENES = [
    {
        "id": "kansas",
        "place": "Kansas prairie",
        "story": "Aunt Em and Uncle Henry's gray prairie, before the cyclone.",
        "spots": [
            _spot("hen", (0.08, 0.62, 0.16, 0.22), "hen", "animal", "en", ("short-e",), ("farm",), inference="It clucked beside the henhouse."),
            _spot("sun", (0.72, 0.08, 0.16, 0.2), "sun", "sky", "un", (), ("weather",), antonym_of="dark"),
            _spot("wheat", (0.40, 0.58, 0.18, 0.24), "wheat", "plant", "eat", (), ("farm",)),
            _spot("pail", (0.22, 0.66, 0.14, 0.2), "pail", "tool", "ail", ("ai",), ("farm", "water"), inference="She pumped water into it."),
            _spot("gate", (0.58, 0.5, 0.16, 0.28), "gate", "place", "ate", ("long-a",), ("farm",)),
        ],
    },
    {
        "id": "cyclone",
        "place": "The cyclone cellar",
        "story": "The wind lifted the house. Toto stayed with Dorothy.",
        "spots": [
            _spot("dog", (0.12, 0.6, 0.16, 0.22), "dog", "animal", "og", ("short-o",), ("toto",), synonym_of="hound"),
            _spot("door", (0.62, 0.42, 0.18, 0.36), "door", "place", "ore", (), ("house",)),
            _spot("rope", (0.34, 0.62, 0.16, 0.18), "rope", "tool", "ope", ("long-o",), ("farm",)),
            _spot("apple", (0.18, 0.38, 0.14, 0.16), "apple", "food", "apple", ("short-a",), ("kitchen",)),
            _spot("cloud", (0.7, 0.1, 0.2, 0.18), "cloud", "sky", "oud", (), ("weather",), antonym_of="clear"),
        ],
    },
    {
        "id": "munchkin",
        "place": "Munchkin land",
        "story": "The house had stopped the Witch of the East. Silver shoes remained.",
        "spots": [
            _spot("shoes", (0.16, 0.64, 0.18, 0.18), "shoes", "clothing", "oo", (), ("travel",), inference="They were silver, and they sparkled on the road."),
            _spot("road", (0.4, 0.7, 0.28, 0.16), "road", "place", "oad", ("long-o",), ("travel",)),
            _spot("flower", (0.68, 0.58, 0.14, 0.2), "flower", "plant", "ower", (), ("garden",)),
            _spot("bird", (0.74, 0.22, 0.14, 0.16), "bird", "animal", "ird", (), ("sky",), synonym_of="fowl"),
            _spot("hat", (0.3, 0.4, 0.14, 0.16), "hat", "clothing", "at", ("short-a",), ("wear",)),
        ],
    },
    {
        "id": "road",
        "place": "Yellow brick road",
        "story": "The Good Witch of the North pointed Dorothy toward the Emerald City.",
        "spots": [
            _spot("brick", (0.1, 0.66, 0.16, 0.18), "brick", "thing", "ick", ("br",), ("road",)),
            _spot("crow", (0.42, 0.28, 0.14, 0.16), "crow", "animal", "ow", ("cr",), ("bird",), synonym_of="raven"),
            _spot("tree", (0.7, 0.3, 0.18, 0.36), "tree", "plant", "ee", ("tr",), ("forest",)),
            _spot("basket", (0.28, 0.5, 0.16, 0.18), "basket", "tool", "asket", (), ("carry",)),
            _spot("sign", (0.52, 0.48, 0.12, 0.24), "sign", "thing", "ign", (), ("road",), inference="The post told travelers which way to walk."),
        ],
    },
    {
        "id": "corn",
        "place": "The cornfield",
        "story": "A stuffed man hung on a pole and wanted brains.",
        "spots": [
            _spot("straw", (0.16, 0.58, 0.16, 0.22), "straw", "thing", "aw", ("str",), ("farm",), inference="It stuck out from the stuffed man's sleeves."),
            _spot("corn", (0.4, 0.5, 0.16, 0.28), "corn", "food", "orn", (), ("farm",)),
            _spot("pole", (0.62, 0.28, 0.1, 0.46), "pole", "thing", "ole", ("long-o",), ("farm",)),
            _spot("crow", (0.78, 0.18, 0.14, 0.16), "crow", "animal", "ow", ("cr",), ("bird",)),
            _spot("patch", (0.2, 0.36, 0.14, 0.14), "patch", "clothing", "atch", (), ("wear",)),
        ],
    },
    {
        "id": "forest",
        "place": "The forest",
        "story": "The Tin Woodman had rusted in the rain with his axe in the air.",
        "spots": [
            _spot("axe", (0.14, 0.55, 0.16, 0.2), "axe", "tool", "acks", ("short-a",), ("chop",), inference="The woodman still held it over his head."),
            _spot("oilcan", (0.36, 0.62, 0.16, 0.18), "oilcan", "tool", "an", (), ("fix",), inference="A few drops freed a rusted joint."),
            _spot("stump", (0.6, 0.6, 0.16, 0.2), "stump", "plant", "ump", (), ("forest",)),
            _spot("tin", (0.74, 0.36, 0.14, 0.22), "tin", "thing", "in", (), ("metal",), synonym_of="metal"),
            _spot("wolf", (0.2, 0.28, 0.16, 0.16), "wolf", "animal", "ulf", (), ("forest",)),
        ],
    },
    {
        "id": "lionwood",
        "place": "Deeper in the woods",
        "story": "A lion bounded out, then admitted he was a coward.",
        "spots": [
            _spot("lion", (0.55, 0.48, 0.22, 0.24), "lion", "animal", "ion", (), ("courage",), antonym_of="mouse"),
            _spot("rabbit", (0.16, 0.64, 0.16, 0.16), "rabbit", "animal", "abit", (), ("forest",), synonym_of="hare"),
            _spot("fern", (0.34, 0.6, 0.14, 0.2), "fern", "plant", "ern", (), ("forest",)),
            _spot("stream", (0.1, 0.78, 0.4, 0.12), "stream", "place", "eam", ("str",), ("water",)),
            _spot("bone", (0.74, 0.66, 0.12, 0.12), "bone", "thing", "one", ("long-o",), ("lion",)),
        ],
    },
    {
        "id": "river",
        "place": "The wide river",
        "story": "The friends built a raft to cross.",
        "spots": [
            _spot("raft", (0.4, 0.62, 0.22, 0.16), "raft", "thing", "aft", (), ("travel",), inference="They poled it across the water."),
            _spot("pole", (0.66, 0.4, 0.08, 0.36), "pole", "tool", "ole", ("long-o",), ("travel",)),
            _spot("fish", (0.18, 0.7, 0.14, 0.12), "fish", "animal", "ish", (), ("water",)),
            _spot("bank", (0.08, 0.5, 0.2, 0.16), "bank", "place", "ank", (), ("water",)),
            _spot("log", (0.74, 0.68, 0.16, 0.12), "log", "thing", "og", (), ("forest",), synonym_of="timber"),
        ],
    },
    {
        "id": "poppy",
        "place": "The poppy field",
        "story": "The scent put the Lion to sleep. Field mice came to help.",
        "spots": [
            _spot("poppy", (0.16, 0.58, 0.14, 0.22), "poppy", "plant", "oppy", (), ("flower",)),
            _spot("wagon", (0.48, 0.6, 0.22, 0.18), "wagon", "thing", "agon", (), ("travel",), inference="The mice pulled it out of the flowers."),
            _spot("mouse", (0.3, 0.72, 0.12, 0.12), "mouse", "animal", "ouse", (), ("small",), antonym_of="lion"),
            _spot("bee", (0.7, 0.28, 0.12, 0.12), "bee", "animal", "ee", (), ("flower",)),
            _spot("petal", (0.6, 0.5, 0.12, 0.14), "petal", "plant", "etal", (), ("flower",)),
        ],
    },
    {
        "id": "gate",
        "place": "Gate of the Emerald City",
        "story": "The Guardian fastened green spectacles on every visitor.",
        "spots": [
            _spot("spectacles", (0.18, 0.48, 0.2, 0.14), "spectacles", "clothing", "ackles", (), ("see",), synonym_of="glasses", inference="Visitors had to wear them before the gate opened."),
            _spot("bell", (0.5, 0.36, 0.12, 0.16), "bell", "thing", "ell", (), ("gate",)),
            _spot("wall", (0.68, 0.3, 0.22, 0.4), "wall", "place", "all", (), ("city",)),
            _spot("key", (0.36, 0.62, 0.12, 0.12), "key", "tool", "ee", (), ("gate",)),
            _spot("guard", (0.46, 0.5, 0.14, 0.28), "guard", "person", "ard", (), ("city",)),
        ],
    },
    {
        "id": "throne",
        "place": "The Wizard's hall",
        "story": "Oz spoke from behind a screen. He was a humbug from Omaha.",
        "spots": [
            _spot("screen", (0.58, 0.36, 0.22, 0.36), "screen", "thing", "een", ("scr",), ("wizard",), inference="The voice came from behind it."),
            _spot("throne", (0.2, 0.5, 0.2, 0.24), "throne", "thing", "one", (), ("wizard",)),
            _spot("lamp", (0.42, 0.2, 0.12, 0.16), "lamp", "thing", "amp", (), ("light",), antonym_of="dark"),
            _spot("curtain", (0.78, 0.4, 0.12, 0.32), "curtain", "thing", "ain", (), ("hide",)),
            _spot("gift", (0.16, 0.7, 0.14, 0.14), "gift", "thing", "ift", (), ("wish",), synonym_of="present"),
        ],
    },
    {
        "id": "south",
        "place": "Glinda's palace",
        "story": "The Good Witch of the South knew how the silver shoes worked.",
        "spots": [
            _spot("book", (0.18, 0.58, 0.16, 0.16), "book", "thing", "ook", (), ("read",), inference="Glinda read the secret of the shoes in it."),
            _spot("rose", (0.4, 0.6, 0.14, 0.2), "rose", "plant", "ose", ("long-o",), ("garden",)),
            _spot("soldier", (0.62, 0.42, 0.14, 0.32), "soldier", "person", "er", (), ("palace",)),
            _spot("pearl", (0.28, 0.4, 0.1, 0.12), "pearl", "thing", "erl", (), ("treasure",)),
            _spot("shoes", (0.78, 0.66, 0.16, 0.14), "shoes", "clothing", "oo", (), ("travel",)),
        ],
    },
    {
        "id": "kalidah",
        "place": "The ravine",
        "story": "A fallen tree was the only bridge, and the Kalidahs were close behind.",
        "spots": [
            _spot("log", (0.36, 0.62, 0.28, 0.14), "log", "thing", "og", (), ("bridge",), inference="The Woodman chopped it so the friends could cross."),
            _spot("tree", (0.08, 0.36, 0.16, 0.32), "tree", "plant", "ee", ("tr",), ("forest",)),
            _spot("wolf", (0.72, 0.48, 0.18, 0.2), "wolf", "animal", "ulf", (), ("wild",), synonym_of="beast"),
            _spot("axe", (0.18, 0.62, 0.14, 0.18), "axe", "tool", "acks", ("short-a",), ("chop",)),
            _spot("rope", (0.78, 0.7, 0.14, 0.14), "rope", "tool", "ope", ("long-o",), ("bridge",)),
        ],
    },
    {
        "id": "witch",
        "place": "The witch's castle",
        "story": "The Wicked Witch of the West had one eye and a golden cap. Water was her end.",
        "spots": [
            _spot("pail", (0.16, 0.62, 0.16, 0.18), "pail", "tool", "ail", ("ai",), ("water",), inference="Dorothy threw the water from it."),
            _spot("hat", (0.4, 0.28, 0.14, 0.16), "hat", "clothing", "at", ("short-a",), ("wear",), synonym_of="cap"),
            _spot("wolf", (0.66, 0.5, 0.16, 0.18), "wolf", "animal", "ulf", (), ("wild",)),
            _spot("bee", (0.74, 0.24, 0.12, 0.12), "bee", "animal", "ee", (), ("sting",)),
            _spot("key", (0.32, 0.66, 0.12, 0.14), "key", "tool", "ee", (), ("castle",)),
        ],
    },
]

CHOICES = [
    {
        "id": "oil",
        "skill": "problem",
        "levels": ("early", "advanced", "pre"),
        "place": "The forest",
        "text": "Rain rusted the Tin Woodman's joints. He cannot lower his axe. Which word helps?",
        "options": [("oilcan", True), ("feather", False), ("drum", False)],
        "why": "In the book, oil from a can lets his joints move again.",
    },
    {
        "id": "mice",
        "skill": "problem",
        "levels": ("early", "advanced"),
        "place": "The poppy field",
        "text": "The Lion has fallen asleep among the poppies. The field mice offer to help. Which word saves him?",
        "options": [("wagon", True), ("crown", False), ("kite", False)],
        "why": "The mice pull a wagon that carries the Lion out of the flowers.",
    },
    {
        "id": "specs",
        "skill": "problem",
        "levels": ("pre", "early", "advanced"),
        "place": "The Emerald City",
        "text": "The Guardian will not open the gate until something covers their eyes. Which word is it?",
        "options": [("spectacles", True), ("mittens", False), ("spoons", False)],
        "why": "Visitors wear green spectacles inside the city.",
    },
    {
        "id": "raft",
        "skill": "problem",
        "levels": ("pre", "early", "advanced"),
        "place": "The river",
        "text": "The yellow road stops at a deep river. What should the friends build?",
        "options": [("raft", True), ("oven", False), ("ladder", False)],
        "why": "They lash logs into a raft and pole across.",
    },
    {
        "id": "straw",
        "skill": "problem",
        "levels": ("early", "advanced"),
        "place": "The road",
        "text": "The Woodman's axe spills the Scarecrow's stuffing. What refills him?",
        "options": [("straw", True), ("nails", False), ("milk", False)],
        "why": "The Scarecrow is stuffed with straw.",
    },
    {
        "id": "read-road",
        "skill": "comprehension",
        "levels": ("advanced", "early"),
        "place": "Munchkin land",
        "text": "Read: The Munchkins thanked Dorothy because the house had stopped the Witch of the East. They told her to follow the road made of yellow bricks. Which word tells the color of that road?",
        "options": [("yellow", True), ("blue", False), ("gray", False)],
        "why": "The sentence says the bricks are yellow.",
    },
    {
        "id": "read-prairie",
        "skill": "comprehension",
        "levels": ("advanced",),
        "place": "Kansas",
        "text": "Read: The prairie was broad and gray. The house was small. Aunt Em had been a young, pretty woman when she came there. Which word tells how the prairie looked?",
        "options": [("gray", True), ("golden", False), ("crowded", False)],
        "why": "The passage says the prairie was gray.",
    },
    {
        "id": "infer-rust",
        "skill": "inference",
        "levels": ("advanced",),
        "place": "The forest",
        "text": "The Woodman stood in the rain until he could not lift his axe. What stopped him?",
        "options": [("rust", True), ("hunger", False), ("darkness", False)],
        "why": "Rain rusts tin. That is why he froze in place.",
    },
    {
        "id": "letter-dog",
        "skill": "category",
        "levels": ("pre",),
        "place": "The cellar",
        "text": "Toto is Dorothy's small friend with a bark and a tail. Which word names an animal?",
        "options": [("dog", True), ("brick", False), ("cup", False)],
        "why": "A dog is an animal. A brick and a cup are not.",
    },
    {
        "id": "seq-house",
        "skill": "comprehension",
        "activity": "sequence",
        "levels": ("pre", "early", "advanced"),
        "place": "Kansas",
        "text": "Which happens first in the story?",
        "options": [("The cyclone lifts the house", True), ("Dorothy meets the Wizard", False), ("The silver shoes take her home", False)],
        "why": "The cyclone comes before the long walk to the city.",
    },
    {
        "id": "sent-road",
        "skill": "comprehension",
        "activity": "sentence",
        "levels": ("pre", "early", "advanced"),
        "place": "The yellow road",
        "text": "Finish the sentence: Dorothy followed the road of yellow ____.",
        "options": [("bricks", True), ("buttons", False), ("clouds", False)],
        "why": "The road is made of yellow bricks.",
    },
    {
        "id": "dir-water",
        "skill": "problem",
        "activity": "directions",
        "levels": ("pre", "early", "advanced"),
        "place": "The castle",
        "text": "The Witch is afraid of water. Follow the story: which thing does Dorothy throw?",
        "options": [("pail", True), ("medal", False), ("book", False)],
        "why": "She throws the water from a pail, and the Witch melts.",
    },
]


def _matches(skill, spot, clue) -> bool:
    word = spot["word"]
    if skill == "letter":
        return word.lower().startswith(clue.lower())
    if skill == "picture":
        return word == clue
    if skill == "rhyme":
        return spot["rhyme"] == clue and word != clue
    if skill == "category":
        return spot["category"] == clue
    if skill == "phonics":
        return clue in spot["phonics"]
    if skill == "synonym":
        return spot["synonym_of"] == clue
    if skill == "antonym":
        return spot["antonym_of"] == clue
    if skill == "association":
        return clue in spot["associations"]
    if skill == "inference":
        return spot["inference"] == clue
    if skill == "spelling":
        return word == clue
    return False


def tasks_for(scene, level, rng):
    """Build one legal assignment from a scene for this reading level."""
    spots = scene["spots"]
    skills = LEVELS[level]["skills"]
    options = []

    def add(skill, prompt, hint, clue, test_clue=None):
        key = test_clue if test_clue is not None else clue
        good = [s for s in spots if _matches(skill, s, key)]
        if good and len(good) < len(spots):
            options.append({"skill": skill, "prompt": prompt, "hint": hint, "clue": key, "kind": "bag"})

    if "letter" in skills:
        for letter in sorted({s["word"][0].upper() for s in spots}):
            add("letter", f"Bring me a word that begins with {letter}.", f"Click pictures until the word starts with {letter}.", letter)
    if "picture" in skills:
        spot = rng.choice(spots)
        add("picture", f"Bring me the word {spot['word']}.", "Click the picture that matches the word.", spot["word"])
    if "spelling" in skills:
        spot = rng.choice(spots)
        spelled = "-".join(spot["word"])
        add("spelling", f"Bring me the picture spelled {spelled}.", "Say each letter, then find the picture.", spot["word"])
    if "rhyme" in skills:
        for spot in spots:
            if not spot["rhyme"]:
                continue
            # Clue is a different word sharing the rhyme key when we have one on the card.
            add(
                "rhyme",
                f"Bring me a word that rhymes with the sound '{spot['rhyme']}'.",
                "Listen to the ending sound, then click pictures.",
                spot["rhyme"],
            )
    if "category" in skills:
        for category in sorted({s["category"] for s in spots}):
            add("category", f"Bring me a word that is a {category}.", f"Look for a picture of a {category}.", category)
    if "phonics" in skills:
        features = sorted({p for s in spots for p in s["phonics"]})
        for feature in features:
            add("phonics", f"Bring me a word with this sound pattern: {feature}.", "Say each word softly and listen.", feature)
    if "synonym" in skills:
        for spot in spots:
            if spot["synonym_of"]:
                add("synonym", f"Bring me a word that means the same as {spot['synonym_of']}.", "Same meaning, different word.", spot["synonym_of"])
    if "antonym" in skills:
        for spot in spots:
            if spot["antonym_of"]:
                add(
                    "antonym",
                    f"Bring me a word that means the opposite of {spot['antonym_of']}.",
                    "Look for the word that is the other way around.",
                    spot["antonym_of"],
                )
    if "association" in skills:
        tags = sorted({tag for s in spots for tag in s["associations"]})
        for tag in tags:
            add("association", f"Bring me something that goes with {tag}.", f"Which picture belongs with {tag}?", tag)
    if "inference" in skills:
        for spot in spots:
            if spot["inference"]:
                add("inference", f"Bring me the word this sentence is about: {spot['inference']}", "Read the sentence, then find the picture.", spot["inference"])
    if not options:
        spot = spots[0]
        options.append(
            {
                "skill": "picture",
                "prompt": f"Bring me the word {spot['word']}.",
                "hint": "Click the matching picture.",
                "clue": spot["word"],
                "kind": "bag",
            }
        )
    return rng.choice(options)


def choice_pool(level):
    return [item for item in CHOICES if level in item["levels"]]


class OzGame:
    """Word-bag reading journey. `oz` starts this game directly."""

    name = "oz"
    title = "Zwiegnet Reading Adventures: Oz"

    def __init__(self, seed=None):
        self.phase = "title"  # title, level, friend, play, map, wish
        self.seed = seed if seed is not None else random.randrange(1, 1_000_000_000)
        self.rng = random.Random(self.seed)
        self.level = None
        self.friend = "dorothy"
        self.bag = []
        self.goal = 0
        self.stops = []
        self.index = 0
        self.selected = None
        self.drag = None
        self.feedback = "Press Enter to begin."
        self.wrong = 0
        self.skills_used = []
        self.rewards = []
        self.buttons = []
        self.anim = 0.0
        self.read_aloud = True
        self.large_text = False
        self.sound = True
        self.speech_t = 0.0
        self.speech_i = 0
        self.lion_free = False
        self.map_return = "title"
        from ..classicui import MenuBar
        self.menu = MenuBar([
            ("Game", [
                ("new", "New journey"),
                ("map", "World map"),
                (None, None),
                ("aloud", "Read aloud"),
                ("largetext", "Large text"),
                ("sound", "Sound"),
                (None, None),
                ("exit", "Exit"),
            ]),
            ("Help", [("how", "How to play"), ("about", "About")]),
        ])
        self._restore()

    def _persist(self) -> None:
        from ..settings import save

        save("oz", {
            "phase": self.phase if self.phase != "map" else self.map_return,
            "level": self.level,
            "friend": self.friend,
            "bag": self.bag,
            "goal": self.goal,
            "index": self.index,
            "wrong": self.wrong,
            "skills_used": self.skills_used,
            "seed": self.seed,
            "feedback": self.feedback,
            "rewards": self.rewards,
            "read_aloud": self.read_aloud,
            "large_text": self.large_text,
            "sound": self.sound,
        })

    def _restore(self) -> None:
        from ..settings import load

        data = load("oz")
        if data.get("phase") not in ("play", "friend", "wish") or not data.get("level"):
            return
        self.start_level(data["level"], seed=data.get("seed"), persist=False)
        self.friend = data.get("friend") or "dorothy"
        self.bag = list(data.get("bag") or [])
        self.index = int(data.get("index") or 0)
        self.wrong = int(data.get("wrong") or 0)
        self.skills_used = list(data.get("skills_used") or [])
        self.phase = data.get("phase") or "play"
        self.feedback = data.get("feedback") or self.feedback
        self.rewards = list(data.get("rewards") or [])
        self.read_aloud = bool(data.get("read_aloud", True))
        self.large_text = bool(data.get("large_text", False))
        self.sound = bool(data.get("sound", True))

    def start_level(self, level: str, seed=None, persist=True) -> None:
        self.level = level
        if seed is not None:
            self.seed = seed
            self.rng = random.Random(seed)
        self.goal = LEVELS[level]["goal"]
        self.bag = []
        self.wrong = 0
        self.skills_used = []
        self.rewards = []
        self.lion_free = False
        self.selected = None
        self.feedback = "Choose who walks with you."
        self.phase = "friend"
        self._build_journey()
        if persist:
            self._persist()

    def _build_journey(self) -> None:
        by_id = {scene["id"]: scene for scene in SCENES}
        chapters = [by_id[name] for name in CHAPTER_IDS if name in by_id][: self.goal]
        choices = choice_pool(self.level)
        self.rng.shuffle(choices)
        stops = []
        choice_i = 0
        for i, scene in enumerate(chapters):
            if choices and i % 3 == 2:
                item = dict(choices[choice_i % len(choices)])
                choice_i += 1
                item["kind"] = "choice"
                item["scene"] = scene
                item["activity"] = item.get("activity") or ACTIVITY_OF.get(item.get("skill"), "comprehension")
                stops.append(item)
            else:
                task = dict(tasks_for(scene, self.level, self.rng))
                task["scene"] = scene
                task["activity"] = ACTIVITY_OF.get(task.get("skill"), "vocabulary")
                stops.append(task)
        self.stops = stops
        self.index = 0
        self.speech_i = 0

    def choose_friend(self, friend: str) -> None:
        self.friend = friend if friend in FRIENDS else "dorothy"
        self.phase = "play"
        self.feedback = f"{FRIEND_NAMES[self.friend]} carries the word bag."
        self.selected = None
        self._persist()

    @property
    def stop(self):
        if 0 <= self.index < len(self.stops):
            return self.stops[self.index]
        return None

    def accepts(self, word: str) -> bool:
        stop = self.stop
        if not stop or stop.get("kind") == "choice":
            return False
        scene = stop["scene"]
        spot = next(s for s in scene["spots"] if s["word"] == word)
        return _matches(stop["skill"], spot, stop["clue"])

    def submit_word(self, word: str) -> bool:
        if self.phase != "play" or not self.stop or self.stop.get("kind") == "choice":
            return False
        if word in self.bag:
            self.feedback = "That word is already in the bag."
            self.selected = None
            return False
        if self.accepts(word):
            self.bag.append(word)
            skill = self.stop["skill"]
            if skill not in self.skills_used:
                self.skills_used.append(skill)
            self.feedback = f"{word} goes into the bag."
            self.selected = None
            if self.sound:
                tone(520, 90, 0.18)
            self._advance()
            return True
        hint = self.stop["hint"]
        if self.friend == "lion" and not self.lion_free:
            self.lion_free = True
            hint = "The Lion steadies you. That miss does not count. " + hint
        else:
            self.wrong += 1
            if self.friend == "dorothy":
                rights = [s["word"] for s in self.stop["scene"]["spots"] if self.accepts(s["word"])]
                if rights:
                    hint = f"It starts with {rights[0][0].upper()}. " + hint
            elif self.friend == "scarecrow":
                hint = f"This is a {self.stop.get('activity', 'word')} puzzle. " + hint
            elif self.friend == "woodman":
                hint = "Listen to the story again. " + hint
        self.feedback = f"{FRIEND_NAMES[self.friend]} says: {hint}"
        self.selected = None
        if self.sound:
            tone(180, 90, 0.15)
        return False

    def submit_choice(self, option_index: int) -> bool:
        stop = self.stop
        if self.phase != "play" or not stop or stop.get("kind") != "choice":
            return False
        word, ok = stop["options"][option_index]
        if ok:
            if word not in self.bag:
                self.bag.append(word)
            skill = stop["skill"]
            if skill not in self.skills_used:
                self.skills_used.append(skill)
            self.feedback = f"{word} is right. {stop['why']}"
            if self.sound:
                tone(520, 90, 0.18)
            self._advance()
            return True
        if self.friend == "lion" and not self.lion_free:
            self.lion_free = True
            self.feedback = "The Lion steadies you. That miss does not count."
        else:
            self.wrong += 1
            self.feedback = f"{FRIEND_NAMES[self.friend]} says: look again at what the story needs."
            if self.sound:
                tone(180, 90, 0.15)
        return False

    def _advance(self) -> None:
        scene = (self.stop or {}).get("scene") or {}
        reward = REWARDS.get(scene.get("id"))
        if reward and reward not in self.rewards:
            self.rewards.append(reward)
        self.index += 1
        self.selected = None
        self.lion_free = False
        self.speech_i = 0
        if len(self.bag) >= self.goal or self.index >= len(self.stops):
            self.phase = "wish"
        self._persist()

    def score(self) -> int:
        bonus = {"pre": 50, "early": 80, "advanced": 120}.get(self.level, 0)
        return max(0, len(self.bag) * 100 - self.wrong * 5 + (bonus if self.phase == "wish" else 0))

    def _menu(self, action):
        if action == "exit":
            return "back"
        if action == "new":
            self.phase = "title"
            self.bag = []
            self.level = None
            self.rewards = []
            self._persist()
        elif action == "map":
            if self.phase != "map":
                self.map_return = self.phase
                self.phase = "map"
            else:
                self.phase = self.map_return or "title"
        elif action == "aloud":
            self.read_aloud = not self.read_aloud
            self._persist()
        elif action == "largetext":
            self.large_text = not self.large_text
            self._persist()
        elif action == "sound":
            self.sound = not self.sound
            self._persist()
        elif action == "how":
            self.menu.open_modal("How to play", [
                ("noop", "Pick a reading level and a friend"),
                ("noop", "Read the page, then bag the picture"),
                ("noop", "1 2 3 answer a choice"),
                ("close", "Close"),
            ])
        elif action == "about":
            self.menu.open_modal("About", [("close", "Zwiegnet Reading Adventures: Oz. Close")])
        return None

    def handle(self, event):
        action = self.menu.handle(event)
        if action == "menu":
            return None
        if action and action != "noop":
            result = self._menu(action)
            if result:
                return result
            return None
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and self.menu.modal is None:
            return "back"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F2:
            self.__init__()
            return None
        if self.phase == "title" and event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.phase = "level"
            self.feedback = "Choose a reading level."
            return None
        if self.phase == "level" and event.type == pygame.KEYDOWN:
            pick = {pygame.K_1: "pre", pygame.K_2: "early", pygame.K_3: "advanced"}.get(event.key)
            if pick:
                self.start_level(pick)
            return None
        if self.phase == "friend" and event.type == pygame.KEYDOWN:
            pick = {pygame.K_1: "dorothy", pygame.K_2: "scarecrow", pygame.K_3: "woodman", pygame.K_4: "lion"}.get(event.key)
            if pick:
                self.choose_friend(pick)
            return None
        if self.phase == "wish" and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.__init__()
            return None
        if self.phase == "map" and event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.phase = self.map_return or "title"
            return None
        if self.phase != "play":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._click_menu(event.pos)
            return None
        stop = self.stop
        if stop and stop.get("kind") == "choice":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                self.submit_choice(event.key - pygame.K_1)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(self._choice_rects()):
                    if rect.collidepoint(event.pos):
                        self.submit_choice(i)
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            spot = self._spot_at(event.pos)
            if spot:
                self.selected = spot["word"]
                self.drag = {"word": spot["word"], "pos": event.pos}
                self.feedback = spot["word"]
            elif self._bag_rect().collidepoint(event.pos) and self.selected:
                self.submit_word(self.selected)
        elif event.type == pygame.MOUSEMOTION and self.drag:
            self.drag["pos"] = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drag:
            word = self.drag["word"]
            self.drag = None
            if self._bag_rect().collidepoint(event.pos):
                self.submit_word(word)
            else:
                self.selected = word
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN and self.selected:
            self.submit_word(self.selected)
        return None

    def _click_menu(self, pos) -> None:
        if self.phase == "title":
            self.phase = "level"
            return
        if self.phase == "level":
            for key, rect in self._level_rects():
                if rect.collidepoint(pos):
                    self.start_level(key)
        elif self.phase == "friend":
            for key, rect in self._friend_rects():
                if rect.collidepoint(pos):
                    self.choose_friend(key)
        elif self.phase == "map":
            self.phase = self.map_return or "title"

    def update(self, dt):
        self.anim += dt
        if self.phase == "play" and self.read_aloud:
            self.speech_t += dt
            if self.speech_t > 0.42:
                self.speech_t = 0
                self.speech_i += 1
                if self.sound:
                    tone(340, 40, 0.08)
        return None

    def prepare_demo(self) -> None:
        self.rng = random.Random(2)
        self.start_level("early", seed=2, persist=False)
        self.choose_friend("dorothy")
        self._pose("poppy")
        self.anim = 1.4
        self.feedback = "Dorothy says: click a picture, then drop the word in the bag."
        self.read_aloud = False

    def _pose(self, scene_id: str) -> None:
        for i, stop in enumerate(self.stops):
            scene = stop.get("scene") or {}
            if scene.get("id") == scene_id:
                self.index = i
                self.phase = "play"
                return


    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, (12, 48, 28), rect, border_radius=8)
        mark = pygame.Surface((rect.w, rect.h // 2), pygame.SRCALPHA)
        draw_mark(mark, mark.get_rect())
        surf.blit(mark, (rect.x, rect.y + 4))
        who = oz_art.character("dorothy", "idle", 0, (rect.w - 16, rect.h // 2))
        surf.blit(who, (rect.x + 8, rect.bottom - who.get_height() - 4))

    def _scene_rect(self):
        top = CHROME_H + 28
        height = HEIGHT - top - 36
        return pygame.Rect(36, top, 620, height)

    def _bag_rect(self):
        return pygame.Rect(700, CHROME_H + 360, 360, 210)

    def _spot_rects(self):
        stop = self.stop
        if not stop or stop.get("kind") == "choice":
            return []
        panel = self._scene_rect()
        rects = []
        for spot in stop["scene"]["spots"]:
            x, y, w, h = spot["box"]
            rects.append((spot, pygame.Rect(panel.x + int(x * panel.w), panel.y + int(y * panel.h), int(w * panel.w), int(h * panel.h))))
        return rects

    def _spot_at(self, pos):
        for spot, rect in self._spot_rects():
            if rect.collidepoint(pos):
                return spot
        return None

    def _choice_rects(self):
        rects = []
        y = CHROME_H + 250
        for i in range(3):
            rects.append(pygame.Rect(700, y + i * 54, 360, 48))
        return rects

    def _level_rects(self):
        keys = ("pre", "early", "advanced")
        return [(key, pygame.Rect(180, 250 + i * 120, 740, 100)) for i, key in enumerate(keys)]

    def _friend_rects(self):
        return [(key, pygame.Rect(40 + i * 265, 200, 250, 420)) for i, key in enumerate(FRIENDS)]

    def _text_size(self, size):
        return size + (6 if self.large_text else 0)

    def _story_words(self, scene):
        text = STORIES.get(scene["id"], scene.get("story", ""))
        return text.split()

    def draw(self, surf) -> None:
        surf.fill((18, 12, 8))
        draw_chrome(surf, self.title, "Enter confirms    Esc menu")
        if self.phase == "title":
            self._draw_title(surf)
        elif self.phase == "level":
            self._draw_levels(surf)
        elif self.phase == "friend":
            self._draw_friends(surf)
        elif self.phase == "map":
            self._draw_map(surf)
        elif self.phase == "wish":
            self._draw_wish(surf)
        else:
            self._draw_play(surf)
        checked = set()
        if self.read_aloud:
            checked.add("aloud")
        if self.large_text:
            checked.add("largetext")
        if self.sound:
            checked.add("sound")
        self.menu.draw(surf, checked=checked)

    def _blit_party(self, surf, panel) -> None:
        frame = int(self.anim * 3) % 2
        pose = "walk"
        spots = [
            ("dorothy", (64, 88)),
            ("toto", (48, 36)),
            ("scarecrow", (64, 88)),
            ("woodman", (64, 88)),
            ("lion", (96, 72)),
        ]
        x = panel.x + 16
        base = panel.bottom - 8
        for who, size in spots:
            if who != "toto" and who != self.friend and who != "dorothy":
                pose_name = "idle"
            else:
                pose_name = "cheer" if who == self.friend else pose
            image = oz_art.character(who, pose_name, frame, size)
            surf.blit(image, (x, base - image.get_height()))
            x += image.get_width() + 8

    def _draw_title(self, surf) -> None:
        bg = oz_art.scene("road", self.anim, (WIDTH, HEIGHT - CHROME_H))
        surf.blit(bg, (0, CHROME_H))
        mark = pygame.Surface((140, 78), pygame.SRCALPHA)
        draw_mark(mark, mark.get_rect())
        surf.blit(mark, (WIDTH // 2 - 70, 96))
        band = pygame.Surface((780, 160), pygame.SRCALPHA)
        band.fill((8, 20, 16, 150))
        surf.blit(band, (WIDTH // 2 - 390, 176))
        big = font(48, bold=True).render("Reading Adventures", True, PRIMARY)
        sub = font(28, bold=True).render("Zwiegnet  ·  Oz", True, GOLD)
        surf.blit(big, big.get_rect(center=(WIDTH // 2, 220)))
        surf.blit(sub, sub.get_rect(center=(WIDTH // 2, 268)))
        body = font(20).render("Read the road. Fill the word bag. The Wizard keeps a promise.", True, (244, 236, 214))
        surf.blit(body, body.get_rect(center=(WIDTH // 2, 312)))
        dos = font(18, mono=True).render("C:\\OZ> oz", True, PRIMARY)
        surf.blit(dos, dos.get_rect(center=(WIDTH // 2, 348)))
        hint = font(18).render("Enter or click to choose a reading level", True, (230, 224, 200))
        surf.blit(hint, hint.get_rect(center=(WIDTH // 2, 390)))
        self._blit_party(surf, pygame.Rect(0, HEIGHT - 200, WIDTH, 180))

    def _draw_levels(self, surf) -> None:
        bg = oz_art.scene("munchkin", self.anim, (WIDTH, HEIGHT - CHROME_H))
        surf.blit(bg, (0, CHROME_H))
        head = font(32, bold=True).render("Who is reading?", True, (255, 248, 220))
        surf.blit(head, (180, 160))
        for key, rect in self._level_rects():
            info = LEVELS[key]
            oz_art.parchment(surf, rect)
            label = font(24, bold=True).render(info["label"], True, (40, 70, 36))
            blurb = font(18).render(info["blurb"], True, INK)
            goal = font(16).render(f"{info['goal']} chapters", True, (90, 60, 30))
            surf.blit(label, (rect.x + 18, rect.y + 14))
            surf.blit(blurb, (rect.x + 18, rect.y + 50))
            surf.blit(goal, (rect.right - 180, rect.y + 18))

    def _draw_friends(self, surf) -> None:
        bg = oz_art.scene("road", self.anim, (WIDTH, HEIGHT - CHROME_H))
        surf.blit(bg, (0, CHROME_H))
        head = font(28, bold=True).render("Choose a friend to carry the bag", True, (255, 248, 220))
        surf.blit(head, (40, 120))
        for key, rect in self._friend_rects():
            oz_art.parchment(surf, rect)
            well = pygame.Rect(rect.x + 12, rect.y + 12, rect.w - 24, rect.h - 72)
            pygame.draw.rect(surf, (214, 196, 150), well, border_radius=6)
            pose = "idle"
            frame = int(self.anim * 2) % 2
            image = oz_art.character(key, pose, frame, (well.w - 8, well.h - 8))
            dest = image.get_rect(midbottom=(well.centerx, well.bottom - 4))
            clip = surf.get_clip()
            surf.set_clip(well)
            surf.blit(image, dest)
            if key == "dorothy":
                toto = oz_art.character("toto", "idle", frame, (70, 52))
                surf.blit(toto, (well.x + 8, well.bottom - toto.get_height() - 4))
            surf.set_clip(clip)
            bar = pygame.Rect(rect.x + 8, rect.bottom - 52, rect.w - 16, 40)
            pygame.draw.rect(surf, (48, 32, 18), bar, border_radius=6)
            name = font(18, bold=True).render(FRIEND_NAMES[key], True, (255, 244, 210))
            surf.blit(name, name.get_rect(center=bar.center))

    def _draw_map(self, surf) -> None:
        bg = oz_art.scene("road", self.anim, (WIDTH, HEIGHT - CHROME_H))
        surf.blit(bg, (0, CHROME_H))
        board = pygame.Rect(80, 120, WIDTH - 160, HEIGHT - 200)
        oz_art.parchment(surf, board)
        title = font(28, bold=True).render("The yellow brick road", True, (40, 70, 36))
        surf.blit(title, (board.x + 24, board.y + 16))
        points = []
        for name in CHAPTER_IDS:
            px, py = MAP_POS[name]
            points.append((board.x + int(px * (board.w - 80)) + 40, board.y + int(py * (board.h - 80)) + 50))
        if len(points) > 1:
            pygame.draw.lines(surf, (196, 150, 40), False, points, 8)
        seen = self.index
        for i, name in enumerate(CHAPTER_IDS):
            pos = points[i]
            here = i == seen and self.phase != "title"
            color = (20, 120, 48) if i < seen else ((220, 180, 40) if here or i == 0 else (120, 90, 50))
            pygame.draw.circle(surf, (40, 24, 12), pos, 16)
            pygame.draw.circle(surf, color, pos, 12)
            label = font(14, bold=True).render(name, True, INK)
            surf.blit(label, (pos[0] + 16, pos[1] - 8))
        hint = font(18).render("Enter returns to the page", True, (90, 60, 30))
        surf.blit(hint, (board.x + 24, board.bottom - 36))

    def _draw_play(self, surf) -> None:
        stop = self.stop
        if not stop:
            return
        frame_rect = pygame.Rect(16, CHROME_H + 8, WIDTH - 32, HEIGHT - CHROME_H - 20)
        oz_art.storybook(surf, frame_rect)
        scene = stop.get("scene") or {"id": "road", "place": stop.get("place", ""), "story": stop.get("text", "")}
        panel = self._scene_rect()
        art = oz_art.scene(scene.get("id", "road"), self.anim, (panel.w, panel.h))
        surf.blit(art, panel.topleft)
        pygame.draw.rect(surf, (92, 58, 32), panel, 3)
        if stop.get("kind") != "choice":
            for spot, rect in self._spot_rects():
                image = oz_art.prop(spot["kind"], (min(72, rect.w), min(72, rect.h)))
                dest = image.get_rect(center=rect.center)
                surf.blit(image, dest)
                if self.selected == spot["word"]:
                    pygame.draw.ellipse(surf, GOLD, dest.inflate(8, 8), 3)
                    chip = font(18, bold=True).render(spot["word"], True, INK)
                    bubble = chip.get_rect(midbottom=(dest.centerx, dest.top - 2)).inflate(12, 6)
                    pygame.draw.rect(surf, (255, 248, 220), bubble, border_radius=6)
                    surf.blit(chip, chip.get_rect(center=bubble.center))
        self._blit_party(surf, panel)
        page = pygame.Rect(panel.right + 16, panel.y, frame_rect.right - panel.right - 36, panel.h)
        oz_art.parchment(surf, page)
        place = font(self._text_size(22), bold=True).render(scene.get("place", stop.get("place", "")), True, (40, 70, 36))
        surf.blit(place, (page.x + 16, page.y + 12))
        activity = stop.get("activity", "vocabulary")
        badge = font(14, bold=True).render(activity, True, (120, 48, 36))
        surf.blit(badge, (page.x + 16, page.y + 40))
        words = self._story_words(scene) if stop.get("kind") != "choice" else stop.get("text", "").split()
        self._draw_words(surf, words, page.x + 16, page.y + 64, page.w - 32)
        if stop.get("kind") == "choice":
            for i, (rect, (word, _ok)) in enumerate(zip(self._choice_rects(), stop["options"])):
                pygame.draw.rect(surf, (255, 248, 220), rect, border_radius=8)
                pygame.draw.rect(surf, (40, 90, 48), rect, 2, border_radius=8)
                label = font(18, bold=True).render(f"{i + 1}.  {word}", True, INK)
                surf.blit(label, label.get_rect(center=rect.center))
        else:
            prompt = stop.get("prompt", "")
            self._wrap(surf, prompt, font(self._text_size(18), bold=True), (20, 90, 40), pygame.Rect(page.x + 12, page.y + 230, page.w - 24, 90), page.x + 16, page.y + 230)
        self._wrap(surf, self.feedback, font(self._text_size(15)), INK, pygame.Rect(page.x + 12, page.y + 320, page.w - 24, 80), page.x + 16, page.y + 320)
        if stop.get("kind") != "choice":
            self._draw_bag(surf, stop, page)

    def _draw_words(self, surf, words, x, y, width) -> None:
        face = font(self._text_size(18))
        cursor = x
        line_y = y
        lit = self.speech_i % max(1, len(words)) if self.read_aloud else -1
        for i, word in enumerate(words):
            chunk = word + " "
            if cursor + face.size(chunk)[0] > x + width:
                cursor = x
                line_y += face.get_linesize()
            if i == lit:
                rect = pygame.Rect(cursor - 2, line_y - 1, face.size(word)[0] + 4, face.get_linesize())
                pygame.draw.rect(surf, (240, 196, 70), rect, border_radius=3)
            surf.blit(face.render(word, True, INK), (cursor, line_y))
            cursor += face.size(chunk)[0]

    def _draw_bag(self, surf, stop, page) -> None:
        rect = pygame.Rect(page.x + 16, page.bottom - 150, page.w - 32, 136)
        image = oz_art.bag_sprite((90, 78))
        surf.blit(image, (rect.x, rect.y))
        title = font(16, bold=True).render(f"Word bag  {len(self.bag)}/{self.goal}", True, (48, 32, 18))
        surf.blit(title, (rect.x + 100, rect.y + 4))
        y = rect.y + 28
        x = rect.x + 100
        for word in self.bag[-6:]:
            chip = font(15, bold=True).render(word, True, INK)
            bubble = pygame.Rect(x, y, chip.get_width() + 12, 22)
            if bubble.right > rect.right:
                break
            pygame.draw.rect(surf, (255, 248, 220), bubble, border_radius=6)
            surf.blit(chip, (bubble.x + 6, bubble.y + 2))
            x = bubble.right + 6
        if self.rewards:
            earned = font(14).render("Items: " + ", ".join(self.rewards[-3:]), True, (90, 60, 30))
            surf.blit(earned, (rect.x + 100, rect.bottom - 22))
        if self.drag:
            chip = font(18, bold=True).render(self.drag["word"], True, INK)
            pos = self.drag["pos"]
            bubble = chip.get_rect(center=pos).inflate(16, 10)
            pygame.draw.rect(surf, (255, 248, 220), bubble, border_radius=6)
            surf.blit(chip, chip.get_rect(center=pos))

    def _draw_wish(self, surf) -> None:
        bg = oz_art.scene("south", self.anim, (WIDTH, HEIGHT - CHROME_H))
        surf.blit(bg, (0, CHROME_H))
        card = pygame.Rect(160, 140, WIDTH - 320, 460)
        oz_art.parchment(surf, card)
        head = font(32, bold=True).render("The Wizard keeps his promise", True, (120, 72, 24))
        surf.blit(head, head.get_rect(center=(card.centerx, card.y + 36)))
        for i, who in enumerate(("scarecrow", "woodman", "lion", "glinda")):
            image = oz_art.character(who, "cheer", int(self.anim * 2) % 2, (100, 120))
            surf.blit(image, (card.x + 30 + i * 140, card.y + 70))
        lines = [
            "The word bag is full.",
            "Dorothy's silver shoes know the way to Kansas.",
            "The Scarecrow has new ideas, the Woodman a silk heart,",
            "and the Lion a medal of courage.",
            f"Reading score {self.score()}    misses {self.wrong}",
            "Skills: " + ", ".join(self.skills_used),
            "Enter plays again.",
        ]
        y = card.y + 220
        for line in lines:
            img = font(20).render(line, True, INK)
            surf.blit(img, img.get_rect(center=(card.centerx, y)))
            y += 30

    def _wrap(self, surf, text, face, color, bounds, x, y) -> None:
        words = text.split()
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if face.size(trial)[0] > bounds.w:
                surf.blit(face.render(line, True, color), (x, y))
                y += face.get_linesize()
                line = word
            else:
                line = trial
        if line:
            surf.blit(face.render(line, True, color), (x, y))
