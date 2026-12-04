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

from ..theme import (
    BG,
    CHROME_H,
    GOLD,
    HEIGHT,
    INK,
    MARK_GREEN,
    MUTED,
    PRIMARY,
    TEXT,
    WIDTH,
    draw_chrome,
    font,
)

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
        "skills": ("phonics", "rhyme", "category", "synonym", "association", "letter"),
    },
    "advanced": {
        "label": "Advanced reader",
        "blurb": "Synonyms, opposites, inference, and short reading.",
        "goal": 10,
        "skills": ("synonym", "antonym", "inference", "category", "comprehension", "problem"),
    },
}

FRIENDS = ("dorothy", "scarecrow", "woodman", "lion")
FRIEND_NAMES = {
    "dorothy": "Dorothy",
    "scarecrow": "Scarecrow",
    "woodman": "Tin Woodman",
    "lion": "Cowardly Lion",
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
        self.phase = "title"  # title, level, friend, play, wish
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
        self.buttons = []
        from ..classicui import MenuBar
        self.menu = MenuBar([
            ("Game", [
                ("new", "New journey"),
                ("exit", "Exit"),
            ]),
            ("Help", [("how", "How to play"), ("about", "About")]),
        ])
        self._restore()

    def _persist(self) -> None:
        from ..settings import save

        save("oz", {
            "phase": self.phase,
            "level": self.level,
            "friend": self.friend,
            "bag": self.bag,
            "goal": self.goal,
            "index": self.index,
            "wrong": self.wrong,
            "skills_used": self.skills_used,
            "seed": self.seed,
            "feedback": self.feedback,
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

    def start_level(self, level: str, seed=None, persist=True) -> None:
        self.level = level
        if seed is not None:
            self.seed = seed
            self.rng = random.Random(seed)
        self.goal = LEVELS[level]["goal"]
        self.bag = []
        self.wrong = 0
        self.skills_used = []
        self.selected = None
        self.feedback = "Choose who walks with you."
        self.phase = "friend"
        self._build_journey()
        if persist:
            self._persist()

    def _build_journey(self) -> None:
        scenes = list(SCENES)
        self.rng.shuffle(scenes)
        choices = choice_pool(self.level)
        self.rng.shuffle(choices)
        stops = []
        scene_i = 0
        choice_i = 0
        while len(stops) < self.goal:
            use_choice = choices and (len(stops) % 3 == 2)
            if use_choice:
                item = dict(choices[choice_i % len(choices)])
                item["kind"] = "choice"
                stops.append(item)
                choice_i += 1
            else:
                scene = scenes[scene_i % len(scenes)]
                scene_i += 1
                task = tasks_for(scene, self.level, self.rng)
                task = dict(task)
                task["scene"] = scene
                stops.append(task)
        self.stops = stops
        self.index = 0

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
            self._advance()
            return True
        self.wrong += 1
        self.feedback = f"{FRIEND_NAMES[self.friend]} says: {self.stop['hint']}"
        self.selected = None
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
            self._advance()
            return True
        self.wrong += 1
        self.feedback = f"{FRIEND_NAMES[self.friend]} says: look again at what the story needs."
        return False

    def _advance(self) -> None:
        self.index += 1
        self.selected = None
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
            self._persist()
        elif action == "how":
            self.menu.open_modal("How to play", [
                ("noop", "Pick a reading level and a friend"),
                ("noop", "Click a picture, then the word bag"),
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

    def update(self, dt):
        return None

    def prepare_demo(self) -> None:
        self.rng = random.Random(2)
        self.start_level("early")
        self.choose_friend("scarecrow")
        # Solve the first stop so the bag and the next prompt are both visible.
        stop = self.stop
        if stop and stop.get("kind") != "choice":
            for spot in stop["scene"]["spots"]:
                if self.accepts(spot["word"]):
                    self.submit_word(spot["word"])
                    break
        stop = self.stop
        if stop and stop.get("kind") != "choice":
            self.selected = stop["scene"]["spots"][0]["word"]
            self.feedback = f"{FRIEND_NAMES[self.friend]} says: click a picture, then drop the word in the bag."

    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, (0, 0, 0), rect, border_radius=8)
        pygame.draw.rect(surf, (20, 90, 40), rect.inflate(-16, -20), border_radius=4)
        label = font(22, bold=True, mono=True).render("OZ", True, PRIMARY)
        surf.blit(label, label.get_rect(center=rect.center))

    def _scene_rect(self):
        return pygame.Rect(28, CHROME_H + 16, 700, 520)

    def _bag_rect(self):
        return pygame.Rect(760, CHROME_H + 250, 300, 220)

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
        y = CHROME_H + 360
        for i in range(3):
            rects.append(pygame.Rect(80 + i * 330, y, 300, 72))
        return rects

    def _level_rects(self):
        keys = ("pre", "early", "advanced")
        return [(key, pygame.Rect(260, 220 + i * 110, 580, 90)) for i, key in enumerate(keys)]

    def _friend_rects(self):
        return [(key, pygame.Rect(80 + i * 250, 280, 220, 220)) for i, key in enumerate(FRIENDS)]

    def _draw_object(self, surf, kind, rect) -> None:
        pygame.draw.rect(surf, (255, 248, 220), rect, border_radius=8)
        pygame.draw.rect(surf, INK, rect, 2, border_radius=8)
        c = rect.center
        if kind in ("hen", "bird", "crow"):
            pygame.draw.ellipse(surf, (80, 80, 90) if kind != "hen" else (210, 170, 70), rect.inflate(-18, -16))
            pygame.draw.polygon(surf, GOLD, [(rect.right - 16, c[1]), (rect.right - 4, c[1] - 4), (rect.right - 4, c[1] + 4)])
        elif kind == "dog":
            pygame.draw.ellipse(surf, (120, 80, 40), rect.inflate(-14, -16))
            pygame.draw.circle(surf, (90, 60, 30), (rect.right - 16, rect.y + 16), 8)
        elif kind in ("sun",):
            pygame.draw.circle(surf, GOLD, c, min(rect.w, rect.h) // 3)
        elif kind in ("tree", "stump", "fern", "wheat", "corn", "poppy", "flower", "rose", "petal"):
            pygame.draw.rect(surf, (110, 70, 30), (c[0] - 4, c[1], 8, rect.h // 3))
            pygame.draw.circle(surf, MARK_GREEN if kind != "poppy" else (200, 40, 60), (c[0], rect.y + 16), 12)
        elif kind in ("shoes",):
            pygame.draw.ellipse(surf, (190, 190, 200), (rect.x + 8, rect.centery, rect.w // 2, rect.h // 2))
            pygame.draw.ellipse(surf, (190, 190, 200), (rect.centerx, rect.centery, rect.w // 2, rect.h // 2))
        elif kind in ("pail", "oilcan", "basket"):
            pygame.draw.rect(surf, (70, 120, 160), rect.inflate(-16, -14), border_radius=4)
        else:
            pygame.draw.circle(surf, (90, 140, 180), c, min(rect.w, rect.h) // 4)

    def _draw_scene_art(self, surf, scene) -> None:
        panel = self._scene_rect()
        sky = {
            "kansas": (186, 206, 214),
            "cyclone": (70, 78, 110),
            "poppy": (150, 196, 150),
            "gate": (36, 130, 78),
            "throne": (24, 110, 64),
            "south": (214, 170, 196),
            "corn": (150, 196, 230),
            "forest": (120, 160, 110),
            "river": (120, 180, 220),
        }.get(scene["id"], (130, 186, 230))
        pygame.draw.rect(surf, sky, panel)
        pygame.draw.rect(surf, (40, 24, 12), panel, 6)
        for i in range(8):
            pygame.draw.circle(surf, (255, 255, 255), (panel.x + 40 + i * 80, panel.y + 36 + (i % 3) * 8), 16)
        ground = pygame.Rect(panel.x, panel.bottom - 110, panel.w, 110)
        pygame.draw.rect(surf, (64, 150, 52), ground)
        pygame.draw.rect(surf, (40, 110, 36), (panel.x, panel.bottom - 28, panel.w, 28))
        if scene["id"] in ("road", "munchkin", "corn", "gate"):
            pygame.draw.rect(surf, (230, 190, 40), (panel.x + 30, panel.bottom - 58, panel.w - 60, 26))
            for i in range(12):
                pygame.draw.rect(surf, (190, 140, 20), (panel.x + 36 + i * ((panel.w - 70) // 12), panel.bottom - 54, 18, 18), 1)
        if scene["id"] == "cyclone":
            pygame.draw.arc(surf, (40, 40, 60), panel.inflate(-80, -80), 0.4, 5.5, 18)
        if scene["id"] in ("forest", "lionwood"):
            for i in range(5):
                tx = panel.x + 40 + i * 120
                pygame.draw.rect(surf, (90, 60, 30), (tx, panel.centery, 14, 90))
                pygame.draw.circle(surf, (30, 110, 40), (tx + 7, panel.centery), 28)
        title = font(22, bold=True).render(scene["place"], True, (20, 16, 8))
        banner = title.get_rect(topleft=(panel.x + 16, panel.y + 10)).inflate(16, 8)
        pygame.draw.rect(surf, (255, 244, 210), banner)
        pygame.draw.rect(surf, (40, 24, 12), banner, 2)
        surf.blit(title, (panel.x + 24, panel.y + 14))

    def draw(self, surf) -> None:
        surf.fill((8, 12, 10))
        draw_chrome(surf, self.title, "Point and select   Enter confirms   Esc menu")
        if self.phase == "title":
            self._draw_title(surf)
        elif self.phase == "level":
            self._draw_levels(surf)
        elif self.phase == "friend":
            self._draw_friends(surf)
        elif self.phase == "wish":
            self._draw_wish(surf)
        else:
            self._draw_play(surf)
        prompt = font(18, mono=True).render("C:\\OZ>", True, PRIMARY)
        surf.blit(prompt, (28, HEIGHT - 36))
        self.menu.draw(surf)

    def _draw_title(self, surf) -> None:
        big = font(54, bold=True, mono=True).render("READING ADVENTURES", True, PRIMARY)
        sub = font(28, mono=True).render("ZWIEGNET  :  OZ", True, GOLD)
        body = font(20).render("Collect words for the Wizard. A wish is waiting.", True, TEXT)
        dos = font(18, mono=True).render("C:\\OZ> oz", True, PRIMARY)
        surf.blit(big, big.get_rect(center=(WIDTH // 2, 240)))
        surf.blit(sub, sub.get_rect(center=(WIDTH // 2, 300)))
        surf.blit(body, body.get_rect(center=(WIDTH // 2, 380)))
        surf.blit(dos, dos.get_rect(center=(WIDTH // 2, 460)))
        hint = font(18).render("Enter or click to choose a reading level", True, MUTED)
        surf.blit(hint, hint.get_rect(center=(WIDTH // 2, 520)))

    def _draw_levels(self, surf) -> None:
        head = font(32, bold=True).render("Who is reading?", True, PRIMARY)
        surf.blit(head, (260, 150))
        for key, rect in self._level_rects():
            info = LEVELS[key]
            pygame.draw.rect(surf, (16, 32, 28), rect, border_radius=8)
            pygame.draw.rect(surf, PRIMARY, rect, 2, border_radius=8)
            label = font(24, bold=True).render(info["label"], True, PRIMARY)
            blurb = font(18).render(info["blurb"], True, TEXT)
            goal = font(16).render(f"{info['goal']} words for the wish", True, MUTED)
            surf.blit(label, (rect.x + 16, rect.y + 12))
            surf.blit(blurb, (rect.x + 16, rect.y + 44))
            surf.blit(goal, (rect.right - 220, rect.y + 16))

    def _draw_friends(self, surf) -> None:
        head = font(28, bold=True).render("Choose a friend to carry the bag", True, PRIMARY)
        surf.blit(head, (80, 160))
        for key, rect in self._friend_rects():
            pygame.draw.rect(surf, (16, 32, 28), rect, border_radius=8)
            pygame.draw.rect(surf, GOLD, rect, 2, border_radius=8)
            self._portrait(surf, key, rect.inflate(-40, -70))
            name = font(18, bold=True).render(FRIEND_NAMES[key], True, TEXT)
            surf.blit(name, name.get_rect(midbottom=(rect.centerx, rect.bottom - 12)))

    def _portrait(self, surf, who, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.circle(surf, (230, 200, 160), (rect.centerx, rect.y + 28), 22)
        if who == "scarecrow":
            pygame.draw.rect(surf, (150, 110, 40), (rect.centerx - 24, rect.y + 48, 48, 40))
            pygame.draw.rect(surf, GOLD, (rect.centerx - 28, rect.y + 4, 56, 10))
        elif who == "woodman":
            pygame.draw.rect(surf, (180, 190, 200), (rect.centerx - 22, rect.y + 46, 44, 46))
            pygame.draw.polygon(surf, (160, 170, 180), [(rect.centerx, rect.y - 4), (rect.centerx - 16, rect.y + 24), (rect.centerx + 16, rect.y + 24)])
        elif who == "lion":
            pygame.draw.ellipse(surf, (200, 140, 40), (rect.x, rect.y + 30, rect.w, rect.h - 20))
            pygame.draw.circle(surf, (180, 110, 30), (rect.centerx, rect.y + 36), 20)
        else:
            pygame.draw.rect(surf, (70, 110, 170), (rect.centerx - 20, rect.y + 48, 40, 36))

    def _draw_play(self, surf) -> None:
        stop = self.stop
        if not stop:
            return
        if stop.get("kind") == "choice":
            self._draw_choice(surf, stop)
        else:
            scene = stop["scene"]
            self._draw_scene_art(surf, scene)
            for spot, rect in self._spot_rects():
                self._draw_object(surf, spot["kind"], rect)
                if self.selected == spot["word"]:
                    chip = font(18, bold=True).render(spot["word"], True, INK)
                    bubble = chip.get_rect(midbottom=(rect.centerx, rect.top - 4)).inflate(12, 8)
                    pygame.draw.rect(surf, (255, 248, 220), bubble, border_radius=6)
                    surf.blit(chip, chip.get_rect(center=bubble.center))
            story = font(16).render(scene["story"], True, INK)
            surf.blit(story, (self._scene_rect().x + 12, self._scene_rect().bottom - 28))
        self._draw_bag(surf, stop)

    def _draw_choice(self, surf, stop) -> None:
        panel = pygame.Rect(28, CHROME_H + 16, WIDTH - 56, 300)
        pygame.draw.rect(surf, (230, 240, 220), panel, border_radius=8)
        place = font(20, bold=True).render(stop["place"], True, INK)
        surf.blit(place, (panel.x + 16, panel.y + 12))
        self._wrap(surf, stop["text"], font(22), INK, panel.inflate(-32, -70), panel.x + 16, panel.y + 48)
        for i, (rect, (word, _ok)) in enumerate(zip(self._choice_rects(), stop["options"])):
            pygame.draw.rect(surf, (255, 248, 220), rect, border_radius=8)
            pygame.draw.rect(surf, PRIMARY, rect, 2, border_radius=8)
            label = font(24, bold=True).render(f"{i + 1}.  {word}", True, INK)
            surf.blit(label, label.get_rect(center=rect.center))

    def _draw_bag(self, surf, stop) -> None:
        rect = self._bag_rect()
        pygame.draw.ellipse(surf, (120, 78, 36), rect)
        pygame.draw.ellipse(surf, MARK_GREEN, rect, 3)
        title = font(20, bold=True).render(f"Word bag  {len(self.bag)}/{self.goal}", True, (255, 248, 220))
        surf.blit(title, (rect.x + 16, rect.y + 16))
        y = rect.y + 52
        for word in self.bag[-8:]:
            chip = font(18, bold=True).render(word, True, INK)
            bubble = pygame.Rect(rect.x + 20, y, chip.get_width() + 16, 26)
            pygame.draw.rect(surf, (255, 248, 220), bubble, border_radius=6)
            surf.blit(chip, (bubble.x + 8, bubble.y + 2))
            y += 30
        prompt = stop["prompt"] if stop.get("kind") != "choice" else "Choose the word that solves the scene."
        self._wrap(surf, prompt, font(20, bold=True), PRIMARY, pygame.Rect(750, CHROME_H + 16, 320, 120), 756, CHROME_H + 20)
        self._wrap(surf, self.feedback, font(16), TEXT, pygame.Rect(750, CHROME_H + 130, 320, 100), 756, CHROME_H + 140)
        if self.drag:
            chip = font(20, bold=True).render(self.drag["word"], True, INK)
            pos = self.drag["pos"]
            bubble = chip.get_rect(center=pos).inflate(16, 10)
            pygame.draw.rect(surf, (255, 248, 220), bubble, border_radius=6)
            surf.blit(chip, chip.get_rect(center=pos))

    def _draw_wish(self, surf) -> None:
        head = font(36, bold=True).render("The Wizard keeps his promise", True, GOLD)
        surf.blit(head, head.get_rect(center=(WIDTH // 2, 160)))
        lines = [
            "You filled the word bag.",
            "Dorothy's silver shoes know the way to Kansas.",
            "The Scarecrow has new ideas, the Woodman a heart,",
            "and the Lion a medal of courage.",
            f"Reading score {self.score()}    misses {self.wrong}",
            "Skills: " + ", ".join(self.skills_used),
            "Enter plays again.",
        ]
        y = 230
        for line in lines:
            img = font(22).render(line, True, TEXT)
            surf.blit(img, img.get_rect(center=(WIDTH // 2, y)))
            y += 36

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
