"""Westward Trail — an original 1840s wagon journey.

Outfitting, pace, rations, river crossings, hunting, illness, landmarks,
and a score at the valley. This is not The Oregon Trail and does not use
that name or its publisher's text or art.
"""

from __future__ import annotations

import random

import pygame

from ..theme import (
    BG,
    BG_CODE,
    BORDER,
    CHROME_H,
    DANGER,
    GOLD,
    HEIGHT,
    INK,
    MARK_GREEN,
    MUTED,
    PRIMARY,
    TEXT,
    WIDTH,
    Button,
    draw_chrome,
    draw_panel,
    font,
)

JOBS = (
    ("merchant", "Merchant", 1600, 1.0, "A full purse and a careful pace."),
    ("wagonwright", "Wagonwright", 800, 1.35, "Less cash, and you know the wagon."),
    ("homesteader", "Homesteader", 400, 1.7, "A thin stake and a long road."),
)
PACES = {"steady": 16, "strenuous": 24, "grueling": 32}
RATION_LBS = {"meager": 1, "filling": 2, "generous": 3}
PRICES = {
    "oxen": 40,
    "food": 0.20,
    "clothing": 10,
    "ammo": 2,
    "wheel": 10,
    "axle": 10,
    "tongue": 10,
    "medicine": 25,
}
LANDMARKS = (
    (0, "Independence", "town", False, "The outfits are sold and the road west begins."),
    (102, "Kansas River", "river", True, "The Kansas is up. Choose how to cross."),
    (180, "Big Blue River", "river", False, "The Big Blue has no ferry this week."),
    (319, "Fort Kearny", "fort", False, "A stockade on the Platte. Traders are in."),
    (554, "Chimney Rock", "sight", False, "The spire shows above the plain."),
    (640, "Fort Laramie", "fort", False, "You can trade before the hills."),
    (815, "Independence Rock", "sight", False, "Names of other travelers mark the stone."),
    (947, "South Pass", "sight", False, "The divide. Rivers on the far side run west."),
    (1218, "Fort Hall", "fort", False, "Last busy post before the Snake."),
    (1360, "Snake River", "river", True, "The Snake is cold and fast."),
    (1540, "Fort Boise", "fort", False, "A short rest and a chance to trade."),
    (1750, "The Dalles", "sight", False, "The Columbia narrows between cliffs."),
    (1920, "Willamette Valley", "end", False, "The valley opens. The journey can end here."),
)
END_MILES = LANDMARKS[-1][0]


class Trail:
    def __init__(self, seed=1, leader="Harper", job="homesteader"):
        self.rng = random.Random(seed)
        self.leader = leader or "Harper"
        self.job_id = job
        self.job = next(item for item in JOBS if item[0] == job)
        self.money = float(self.job[2])
        self.oxen = 0
        self.food = 0
        self.clothing = 0
        self.ammo = 0
        self.parts = {"wheel": 0, "axle": 0, "tongue": 0}
        self.medicine = 0
        self.pace = "steady"
        self.rations = "filling"
        self.party = [
            {"name": self.leader, "health": 100, "sick": ""},
            {"name": "Inez", "health": 100, "sick": ""},
            {"name": "Jonah", "health": 100, "sick": ""},
            {"name": "Ruth", "health": 100, "sick": ""},
            {"name": "Sam", "health": 100, "sick": ""},
        ]
        self.miles = 0
        self.day = 0
        self.phase = "store"  # store, trail, river, illness, broken, won, lost
        self.next_landmark = 1
        self.journal = ["Independence. The wagon is still empty."]
        self.pending_river = None
        self.sick_name = ""

    def to_dict(self) -> dict:
        return {
            "leader": self.leader,
            "job_id": self.job_id,
            "money": self.money,
            "oxen": self.oxen,
            "food": self.food,
            "clothing": self.clothing,
            "ammo": self.ammo,
            "parts": self.parts,
            "medicine": self.medicine,
            "pace": self.pace,
            "rations": self.rations,
            "party": self.party,
            "miles": self.miles,
            "day": self.day,
            "phase": self.phase,
            "next_landmark": self.next_landmark,
            "journal": self.journal[-40:],
            "pending_river": self.pending_river,
            "sick_name": self.sick_name,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Trail":
        trail = cls(seed=1, leader=data.get("leader", "Harper"), job=data.get("job_id", "homesteader"))
        for key in ("money", "oxen", "food", "clothing", "ammo", "medicine", "pace", "rations", "miles", "day", "phase", "next_landmark", "sick_name"):
            if key in data:
                setattr(trail, key, data[key])
        if isinstance(data.get("parts"), dict):
            trail.parts.update(data["parts"])
        if isinstance(data.get("party"), list):
            trail.party = data["party"]
        trail.journal = list(data.get("journal") or trail.journal)
        trail.pending_river = data.get("pending_river")
        return trail

    def alive(self):
        return [p for p in self.party if p["health"] > 0]

    def buy(self, item: str, qty: int) -> bool:
        if qty <= 0 or self.phase != "store":
            return False
        if item == "food":
            cost = PRICES["food"] * qty
        elif item in self.parts:
            cost = PRICES[item] * qty
        elif item in PRICES:
            cost = PRICES[item] * qty
        else:
            return False
        if cost > self.money + 1e-6:
            return False
        self.money -= cost
        if item == "oxen":
            self.oxen += qty
        elif item == "food":
            self.food += qty
        elif item == "clothing":
            self.clothing += qty
        elif item == "ammo":
            self.ammo += qty * 20
        elif item == "medicine":
            self.medicine += qty
        elif item in self.parts:
            self.parts[item] += qty
        return True

    def depart(self) -> str:
        if self.oxen < 1:
            return "Buy at least one yoke of oxen."
        if self.food < 50:
            return "Pack at least 50 pounds of food."
        self.phase = "trail"
        self.journal.append(f"{self.leader} rolls out of Independence as a {self.job[1].lower()}.")
        return ""

    def set_pace(self, pace: str) -> None:
        if pace in PACES and self.phase == "trail":
            self.pace = pace
            self.journal.append(f"Pace set to {pace}.")

    def set_rations(self, rations: str) -> None:
        if rations in RATION_LBS and self.phase == "trail":
            self.rations = rations
            self.journal.append(f"Rations set to {rations}.")

    def rest(self, days: int = 3) -> None:
        if self.phase not in ("trail", "illness"):
            return
        for _ in range(days):
            self._eat()
            self.day += 1
            for person in self.alive():
                person["health"] = min(100, person["health"] + 8)
                if person["sick"] and self.rng.random() < 0.4:
                    person["sick"] = ""
        self.journal.append(f"Rested {days} days. Food is {int(self.food)} lb.")
        if self.phase == "illness" and not any(p["sick"] for p in self.alive()):
            self.phase = "trail"
            self.sick_name = ""

    def use_medicine(self) -> bool:
        if self.medicine <= 0:
            self.journal.append("No medicine left in the box.")
            return False
        self.medicine -= 1
        for person in self.alive():
            if person["sick"]:
                person["sick"] = ""
                person["health"] = min(100, person["health"] + 25)
        self.journal.append("Medicine is used. The fever eases.")
        if self.phase == "illness":
            self.phase = "trail"
            self.sick_name = ""
        return True

    def add_meat(self, pounds: int) -> None:
        self.food += max(0, pounds)
        self.journal.append(f"The hunt adds {pounds} pounds. Food is {int(self.food)} lb.")

    def travel(self) -> list[str]:
        """Advance day by day until a decision, a landmark, or eight days."""
        logs = []
        if self.phase != "trail":
            return logs
        for _ in range(8):
            if self.phase != "trail":
                break
            self._one_day(logs)
        self.journal.extend(logs[-6:])
        return logs

    def _one_day(self, logs) -> None:
        self.day += 1
        self._eat()
        if not self.alive() or self.party[0]["health"] <= 0:
            self.phase = "lost"
            logs.append("The party cannot go on.")
            return
        pace_cost = {"steady": 0, "strenuous": 2, "grueling": 4}[self.pace]
        ration_help = {"meager": -2, "filling": 1, "generous": 2}[self.rations]
        for person in self.alive():
            person["health"] = max(0, min(100, person["health"] - pace_cost + ration_help))
        weather = self.rng.choice((1.0, 1.0, 0.7, 0.45))
        gained = int(PACES[self.pace] * weather * max(0.4, self.oxen / 3))
        self.miles += gained
        logs.append(f"Day {self.day}: {gained} miles. Total {self.miles}.")
        self._maybe_landmark(logs)
        if self.phase != "trail":
            return
        self._maybe_event(logs)
        if self.phase != "trail":
            return
        self._maybe_illness(logs)

    def _eat(self) -> None:
        need = RATION_LBS[self.rations] * len(self.alive())
        if self.food >= need:
            self.food -= need
        else:
            self.food = 0
            for person in self.alive():
                person["health"] = max(0, person["health"] - 8)

    def _maybe_landmark(self, logs) -> None:
        while self.next_landmark < len(LANDMARKS) and self.miles >= LANDMARKS[self.next_landmark][0]:
            miles, name, kind, ferry, text = LANDMARKS[self.next_landmark]
            self.miles = max(self.miles, miles)
            self.next_landmark += 1
            logs.append(f"{name}. {text}")
            if kind == "end":
                self.phase = "won"
                return
            if kind == "river":
                self.phase = "river"
                self.pending_river = {"name": name, "ferry": ferry, "miles": miles}
                return

    def cross_river(self, method: str) -> str:
        if self.phase != "river" or not self.pending_river:
            return ""
        name = self.pending_river["name"]
        ferry = self.pending_river["ferry"]
        note = ""
        if method == "ferry":
            if not ferry:
                return "No ferry runs here."
            if self.money < 8:
                return "The ferry costs $8."
            self.money -= 8
            note = f"A ferry carries the wagon over the {name}."
        elif method == "ford":
            if self.rng.random() < 0.28:
                lost = min(self.food, 40)
                self.food -= lost
                note = f"The ford is deep. {lost} pounds of food wash away."
            else:
                note = f"The oxen find footing and ford the {name}."
        elif method == "float":
            if self.rng.random() < 0.22:
                if self.parts["wheel"] > 0:
                    self.parts["wheel"] -= 1
                    note = "The caulked wagon takes water. A wheel splits and the spare is used."
                else:
                    self.phase = "broken"
                    self.pending_river = None
                    self.journal.append("The float springs a wheel and there is no spare.")
                    return "The float springs a wheel and there is no spare."
            else:
                note = "The caulked bed floats across."
        elif method == "wait":
            self.rest(3)
            note = "You wait three days for lower water, then ford."
            if self.rng.random() < 0.15:
                self.food = max(0, self.food - 15)
                note += " A little food still spoils on the bank."
        else:
            return "Choose ford, float, ferry, or wait."
        self.pending_river = None
        self.phase = "trail" if self.phase == "river" else self.phase
        self.journal.append(note)
        return note

    def _maybe_event(self, logs) -> None:
        roll = self.rng.random()
        if roll > 0.28:
            return
        event = self.rng.choice(("berries", "wheel", "ox", "storm", "trail", "trader"))
        if event == "berries":
            self.food += 15
            logs.append("Wild berries add 15 pounds of food.")
        elif event == "wheel":
            if self.parts["wheel"] > 0:
                self.parts["wheel"] -= 1
                logs.append("A wheel cracks. The spare goes on.")
            else:
                self.phase = "broken"
                logs.append("A wheel cracks and there is no spare.")
        elif event == "ox":
            if self.oxen > 0:
                self.oxen -= 1
                logs.append("An ox goes lame and is left behind.")
                if self.oxen == 0:
                    self.phase = "lost"
                    logs.append("Without oxen the wagon stops.")
        elif event == "storm":
            logs.append("A storm holds the wagon. The day is short.")
            self.miles = max(0, self.miles - 8)
        elif event == "trail":
            logs.append("The track fades. You lose a few miles finding it.")
            self.miles = max(0, self.miles - 10)
        else:
            if self.money >= 10:
                self.money -= 10
                self.food += 30
                logs.append("A trader sells 30 pounds of food for $10.")

    def _maybe_illness(self, logs) -> None:
        if self.rng.random() > 0.12:
            return
        people = self.alive()
        if not people:
            return
        person = self.rng.choice(people)
        name = self.rng.choice(("trail fever", "cholera", "ague", "a snakebite"))
        person["sick"] = name
        person["health"] = max(0, person["health"] - 18)
        severe = name in ("cholera", "a snakebite")
        logs.append(f"{person['name']} comes down with {name}.")
        if severe:
            self.phase = "illness"
            self.sick_name = f"{person['name']} has {name}."

    def trade_at_fort(self) -> str:
        if self.money < 12 or self.food > 400:
            return "Nothing useful is for sale, or the purse is thin."
        self.money -= 12
        self.food += 40
        self.journal.append("At the post you buy 40 pounds of food for $12.")
        return "Bought 40 pounds of food."

    def repair(self) -> str:
        if self.phase != "broken":
            return ""
        if self.parts["wheel"] > 0:
            self.parts["wheel"] -= 1
            self.phase = "trail"
            self.journal.append("A spare wheel goes on. The wagon rolls.")
            return "Repaired with a spare wheel."
        self.day += 2
        self._eat()
        self._eat()
        if self.money >= 12:
            self.money -= 12
            self.phase = "trail"
            self.journal.append("A passing outfit sells a wheel for $12.")
            return "Bought a wheel from a passerby."
        self.journal.append("You wait, but no spare wheel appears.")
        return "Still missing a wheel."

    def score(self) -> int:
        alive = len(self.alive())
        if self.phase != "won":
            return alive * 40 + int(self.miles / 10)
        base = 1000 + alive * 400 + int(min(self.food, 400)) + self.oxen * 25
        base += max(0, 160 - self.day)
        return int(base * self.job[3])


class Westward:
    name = "westward"

    def __init__(self):
        from ..settings import load

        self.trail = None
        self.phase = "title"
        self.name = "Harper"
        self.job = "homesteader"
        self.message = "An 1840s wagon road from Independence to the Willamette."
        self.hunt = None
        self.buttons: list[Button] = []
        from ..classicui import MenuBar
        self.menu = MenuBar([
            ("Game", [
                ("new", "New journey"),
                ("save", "Save journey"),
                (None, None),
                ("exit", "Exit"),
            ]),
            ("Help", [("about", "About Westward Trail"), ("commands", "Commands")]),
        ])
        saved = load("westward")
        trail_data = saved.get("trail")
        if isinstance(trail_data, dict) and trail_data.get("phase") not in (None, "store"):
            self.trail = Trail.from_dict(trail_data)
            self.phase = "trail"
            self.name = self.trail.leader
            self.job = self.trail.job_id
            self.message = "Saved journey restored."

    def _save(self) -> None:
        from ..settings import save

        if self.trail is None:
            return
        save("westward", {"trail": self.trail.to_dict()})

    def _menu(self, action):
        if action == "exit":
            return "back"
        if action == "new":
            self.trail = None
            self.phase = "title"
            self.message = "A new journey."
            from ..settings import save
            save("westward", {})
        elif action == "save":
            self._save()
            self.message = "Journey saved."
        elif action == "about":
            self.menu.open_modal("About", [("close", "Zwiegnet wagon journey. Close")])
        elif action == "commands":
            self.menu.open_modal("Commands", [
                ("noop", "Travel, rest, hunt, pace, rations"),
                ("noop", "Ford, float, ferry, or wait at rivers"),
                ("close", "Close"),
            ])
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
        if self.phase == "title" and event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            if event.type == pygame.MOUSEBUTTONDOWN or event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.phase = "name"
            return None
        if self.phase == "name" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.phase = "job"
            elif event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif event.unicode.isprintable() and len(self.name) < 16:
                self.name += event.unicode
            return None
        if self.phase == "job":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                self._pick_job(event.key - pygame.K_1)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for i, button in enumerate(self.buttons):
                    if button.hit(event.pos):
                        self._pick_job(i)
            return None
        if self.trail is None:
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._click(event.pos)
        elif event.type == pygame.KEYDOWN:
            self._key(event.key)
        elif self.hunt and event.type == pygame.MOUSEMOTION:
            self.hunt["x"] = event.pos[0]
            self.hunt["y"] = event.pos[1]
        return None

    def _pick_job(self, index: int) -> None:
        self.job = JOBS[index][0]
        self.trail = Trail(seed=random.randrange(1, 9999), leader=self.name or "Harper", job=self.job)
        self.phase = "store"
        self.message = "Buy an outfit. Oxen and food are required."

    def _key(self, key) -> None:
        trail = self.trail
        if self.hunt:
            if key == pygame.K_SPACE:
                self._shoot(self.hunt["x"], self.hunt["y"])
            return
        if trail.phase == "store" and key == pygame.K_RETURN:
            self.message = trail.depart() or "On the road."
            self.phase = "trail"
        elif trail.phase == "trail":
            if key == pygame.K_t:
                trail.travel()
                self.message = trail.journal[-1]
            elif key == pygame.K_h:
                self._start_hunt()
            elif key == pygame.K_r:
                trail.rest()
                self.message = trail.journal[-1]

    def _click(self, pos) -> None:
        trail = self.trail
        if self.hunt:
            self._shoot(*pos)
            return
        for button in self.buttons:
            if not button.hit(pos):
                continue
            label = button.label
            if trail.phase == "store":
                self._store_click(label)
            elif trail.phase == "trail":
                self._trail_click(label)
            elif trail.phase == "river":
                self.message = trail.cross_river(label.split()[0].lower())
            elif trail.phase == "illness":
                if label.startswith("Rest"):
                    trail.rest()
                    self.message = trail.journal[-1]
                elif label.startswith("Medicine"):
                    trail.use_medicine()
                    self.message = trail.journal[-1]
                elif label.startswith("Press"):
                    trail.phase = "trail"
                    self.message = "You press on while someone is ill."
            elif trail.phase == "broken":
                self.message = trail.repair()
            elif trail.phase in ("won", "lost"):
                self.__init__()
            return

    def _store_click(self, label: str) -> None:
        trail = self.trail
        mapping = {
            "Oxen $40": ("oxen", 1),
            "Food 50lb": ("food", 50),
            "Clothes $10": ("clothing", 1),
            "Ammo $2": ("ammo", 1),
            "Wheel $10": ("wheel", 1),
            "Axle $10": ("axle", 1),
            "Tongue $10": ("tongue", 1),
            "Medicine $25": ("medicine", 1),
        }
        if label == "Depart":
            err = trail.depart()
            self.message = err or "The wagon leaves Independence."
            if not err:
                self.phase = "trail"
                self._save()
            return
        item = mapping.get(label)
        if not item:
            return
        if trail.buy(*item):
            self.message = f"Bought {label}."
        else:
            self.message = "Not enough money."

    def _trail_click(self, label: str) -> None:
        trail = self.trail
        if label == "Travel":
            trail.travel()
            self.message = trail.journal[-1]
            self._save()
        elif label == "Rest":
            trail.rest()
            self.message = trail.journal[-1]
        elif label == "Hunt":
            self._start_hunt()
        elif label == "Steady":
            trail.set_pace("steady")
            self.message = "Pace is steady."
        elif label == "Strenuous":
            trail.set_pace("strenuous")
            self.message = "Pace is strenuous."
        elif label == "Grueling":
            trail.set_pace("grueling")
            self.message = "Pace is grueling."
        elif label in ("Meager", "Filling", "Generous"):
            trail.set_rations(label.lower())
            self.message = f"Rations are {label.lower()}."
        elif label == "Trade":
            self.message = trail.trade_at_fort()

    def _start_hunt(self) -> None:
        if self.trail.ammo <= 0:
            self.message = "No ammunition for a hunt."
            return
        self.hunt = {"time": 12.0, "meat": 0, "shots": 0, "x": 500, "y": 400, "animals": []}

    def _shoot(self, x, y) -> None:
        if not self.hunt or self.trail.ammo <= 0:
            return
        self.trail.ammo -= 1
        self.hunt["shots"] += 1
        for animal in self.hunt["animals"]:
            if animal["alive"] and abs(animal["x"] - x) < 28 and abs(animal["y"] - y) < 24:
                animal["alive"] = False
                self.hunt["meat"] += animal["meat"]
                self.message = f"Hit a {animal['kind']}."
                return
        self.message = "The shot misses."

    def update(self, dt):
        if not self.hunt:
            return
        self.hunt["time"] -= dt
        if self.hunt["time"] <= 0 or self.trail.ammo <= 0 and not any(a["alive"] for a in self.hunt["animals"]):
            meat = self.hunt["meat"]
            self.trail.add_meat(meat)
            self.message = self.trail.journal[-1]
            self.hunt = None
            return
        if random.random() < 0.04 and len(self.hunt["animals"]) < 4:
            kind, meat, speed = random.choice((("hare", 12, 140), ("deer", 50, 90), ("grouse", 6, 160)))
            self.hunt["animals"].append({"kind": kind, "meat": meat, "x": 40, "y": random.randint(220, 520), "speed": speed, "alive": True})
        for animal in self.hunt["animals"]:
            if animal["alive"]:
                animal["x"] += animal["speed"] * dt

    def _sync_buttons(self) -> None:
        self.buttons = []
        if self.phase == "job":
            for i, job in enumerate(JOBS):
                self.buttons.append(Button((180, 240 + i * 100, 740, 80), f"{i + 1}. {job[1]}  ${job[2]}"))
            return
        if not self.trail:
            return
        phase = self.trail.phase
        if phase == "store":
            labels = ["Oxen $40", "Food 50lb", "Clothes $10", "Ammo $2", "Wheel $10", "Axle $10", "Tongue $10", "Medicine $25", "Depart"]
        elif phase == "trail":
            labels = ["Travel", "Rest", "Hunt", "Steady", "Strenuous", "Grueling", "Meager", "Filling", "Generous", "Trade"]
        elif phase == "river":
            labels = ["Ford", "Float", "Ferry", "Wait"]
        elif phase == "illness":
            labels = ["Rest", "Medicine", "Press on"]
        elif phase == "broken":
            labels = ["Repair"]
        else:
            labels = ["Play again"]
        for i, label in enumerate(labels):
            col, row = divmod(i, 5) if phase == "trail" else (i, 0)
            if phase == "store":
                self.buttons.append(Button((760, CHROME_H + 24 + i * 48, 300, 40), label))
            elif phase == "trail":
                self.buttons.append(Button((36 + (i % 5) * 150, HEIGHT - 100 + (i // 5) * 44, 140, 36), label))
            else:
                self.buttons.append(Button((36 + i * 180, HEIGHT - 64, 160, 40), label))

    def prepare_demo(self) -> None:
        self.phase = "trail"
        self.name = "Harper"
        self.trail = Trail(seed=4, leader="Harper", job="wagonwright")
        self.trail.buy("oxen", 3)
        self.trail.buy("food", 200)
        self.trail.buy("ammo", 4)
        self.trail.buy("wheel", 1)
        self.trail.buy("medicine", 1)
        self.trail.depart()
        for _ in range(6):
            if self.trail.phase == "river":
                self.trail.cross_river("ford")
            elif self.trail.phase == "illness":
                self.trail.use_medicine()
            elif self.trail.phase == "broken":
                self.trail.repair()
            elif self.trail.phase == "trail":
                self.trail.travel()
            else:
                break
        self.message = self.trail.journal[-1] if self.trail.journal else ""

    def draw_icon(self, surf, rect) -> None:
        rect = pygame.Rect(rect)
        pygame.draw.rect(surf, (150, 190, 220), rect, border_radius=8)
        pygame.draw.rect(surf, (120, 150, 70), (rect.x, rect.centery, rect.w, rect.h // 2))
        pygame.draw.rect(surf, (120, 72, 36), (rect.centerx - 20, rect.centery - 10, 50, 24))
        pygame.draw.circle(surf, INK, (rect.centerx - 8, rect.centery + 16), 6)
        pygame.draw.circle(surf, INK, (rect.centerx + 18, rect.centery + 16), 6)

    def draw(self, surf) -> None:
        surf.fill(BG)
        draw_chrome(surf, "Westward Trail", "Esc menu")
        self._sync_buttons()
        if self.phase == "title":
            self._title(surf)
        elif self.phase == "name":
            self._name(surf)
        elif self.phase == "job":
            self._jobs(surf)
        elif self.hunt:
            self._hunt(surf)
        else:
            self._road(surf)
        for button in self.buttons:
            if self.phase != "job":
                button.draw(surf)
        self.menu.draw(surf)

    def _title(self, surf) -> None:
        title = font(54, bold=True).render("Westward Trail", True, PRIMARY)
        sub = font(24).render("An 1840s wagon journey to the Willamette", True, TEXT)
        surf.blit(title, title.get_rect(center=(WIDTH // 2, 280)))
        surf.blit(sub, sub.get_rect(center=(WIDTH // 2, 340)))
        hint = font(20).render("Enter to outfit a party", True, MUTED)
        surf.blit(hint, hint.get_rect(center=(WIDTH // 2, 420)))
        self._wagon(surf, 360, 460)

    def _name(self, surf) -> None:
        label = font(28, bold=True).render("Party leader", True, PRIMARY)
        surf.blit(label, (180, 240))
        box = pygame.Rect(180, 300, 500, 56)
        pygame.draw.rect(surf, BG_CODE, box, border_radius=8)
        pygame.draw.rect(surf, PRIMARY, box, 2, border_radius=8)
        text = font(28).render(self.name + "|", True, TEXT)
        surf.blit(text, (box.x + 12, box.y + 10))

    def _jobs(self, surf) -> None:
        head = font(32, bold=True).render("Choose the stake you start with", True, PRIMARY)
        surf.blit(head, (180, 160))
        for button, job in zip(self.buttons, JOBS):
            button.draw(surf)
            note = font(16).render(job[4], True, MUTED)
            surf.blit(note, (button.rect.x + 280, button.rect.y + 46))

    def _road(self, surf) -> None:
        trail = self.trail
        self._sky(surf)
        # Horizon band and scrolling prairie, in the style of the 1990 wagon screen.
        pygame.draw.rect(surf, (86, 140, 70), (0, CHROME_H + 250, WIDTH, 230))
        for i in range(18):
            pygame.draw.line(surf, (64, 110, 50), (i * 70, CHROME_H + 280), (i * 70 + 30, CHROME_H + 470), 2)
        self._wagon(surf, 70 + (trail.day * 17) % 220, 390)
        ox = 40 + (trail.day * 17) % 220
        pygame.draw.ellipse(surf, (120, 72, 36), (ox, 400, 34, 18))
        pygame.draw.ellipse(surf, (150, 90, 40), (ox + 28, 404, 30, 16))
        panel = pygame.Rect(430, 36, 640, 300)
        pygame.draw.rect(surf, (0, 0, 0), panel)
        pygame.draw.rect(surf, (180, 180, 140), panel, 2)
        alive = len(trail.alive())
        lines = [
            f"{trail.leader}  ·  {trail.job[1]}",
            f"Day {trail.day}    {trail.miles} miles",
            f"Money ${trail.money:.0f}    Food {int(trail.food)} lb",
            f"Oxen {trail.oxen}    Ammo {trail.ammo}    Medicine {trail.medicine}",
            f"Pace {trail.pace}    Rations {trail.rations}",
            f"Party {alive}/5    Health {trail.party[0]['health']}",
            f"Wheels {trail.parts['wheel']}  Axles {trail.parts['axle']}  Tongues {trail.parts['tongue']}",
        ]
        y = panel.y + 16
        for line in lines:
            surf.blit(font(18, bold=True).render(line, True, TEXT), (panel.x + 16, y))
            y += 28
        here = "On the road"
        for miles, name, _kind, _ferry, _text in LANDMARKS:
            if trail.miles >= miles:
                here = name
        surf.blit(font(20, bold=True).render(here, True, PRIMARY), (panel.x + 16, y))
        bar = pygame.Rect(panel.x + 16, y + 28, panel.w - 32, 12)
        pygame.draw.rect(surf, BORDER, bar, border_radius=4)
        fill = bar.copy()
        fill.w = int(bar.w * min(1, trail.miles / END_MILES))
        pygame.draw.rect(surf, PRIMARY, fill, border_radius=4)
        note = font(18).render(self.message, True, GOLD)
        surf.blit(note, (36, CHROME_H + 24))
        log_y = 250
        for line in trail.journal[-4:]:
            img = font(16).render(line[:70], True, MUTED)
            surf.blit(img, (36, log_y))
            log_y += 22
        if trail.phase in ("won", "lost"):
            banner = "The valley" if trail.phase == "won" else "The trail ends"
            img = font(36, bold=True).render(f"{banner}    score {trail.score()}", True, GOLD)
            surf.blit(img, (36, 360))

    def _sky(self, surf) -> None:
        pygame.draw.rect(surf, (150, 190, 220), (0, CHROME_H, WIDTH, 280))
        pygame.draw.rect(surf, (150, 130, 70), (0, CHROME_H + 280, WIDTH, HEIGHT))
        pygame.draw.circle(surf, GOLD, (960, CHROME_H + 70), 28)

    def _wagon(self, surf, x, y) -> None:
        pygame.draw.rect(surf, (130, 80, 40), (x + 40, y, 90, 36))
        pygame.draw.polygon(surf, (90, 50, 30), [(x + 40, y), (x + 70, y - 28), (x + 130, y)])
        pygame.draw.circle(surf, INK, (x + 58, y + 40), 12)
        pygame.draw.circle(surf, INK, (x + 112, y + 40), 12)
        pygame.draw.rect(surf, (160, 120, 70), (x, y + 8, 36, 16))
        pygame.draw.ellipse(surf, (90, 60, 30), (x - 10, y, 28, 18))

    def _hunt(self, surf) -> None:
        self._sky(surf)
        title = font(28, bold=True).render("Hunt", True, INK)
        surf.blit(title, (36, CHROME_H + 16))
        info = font(18).render(
            f"Time {self.hunt['time']:.0f}s    meat {self.hunt['meat']} lb    ammo {self.trail.ammo}",
            True,
            INK,
        )
        surf.blit(info, (160, CHROME_H + 22))
        for animal in self.hunt["animals"]:
            if not animal["alive"]:
                continue
            color = (120, 70, 30) if animal["kind"] != "grouse" else (70, 70, 80)
            pygame.draw.ellipse(surf, color, (animal["x"], animal["y"], 36, 18))
        pygame.draw.circle(surf, DANGER, (int(self.hunt["x"]), int(self.hunt["y"])), 10, 2)
        hint = font(16).render("Click or Space to shoot. The hunt ends when time runs out.", True, TEXT)
        surf.blit(hint, (36, HEIGHT - 40))

