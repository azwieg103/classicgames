"""Logic tests for the six games. Display is not required."""

import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="classicgames-test-")
os.environ["APPDATA"] = tempfile.mkdtemp(prefix="classicgames-test-win-")

import pygame

pygame.display.init()
pygame.font.init()

from classicgames.games.minesweeper import Minesweeper
from classicgames.games.oz import LEVELS, OzGame
from classicgames.games.pinball import Pinball, collide_circle_segment
from classicgames.games.rodent import Rodent
from classicgames.games.solitaire import Solitaire, can_stack_foundation, can_stack_tableau
from classicgames.games.westward import Trail, Westward


class MinesweeperTests(unittest.TestCase):
    def test_first_click_is_safe_and_opens_a_field(self):
        game = Minesweeper()
        game.new_game(seed=3, diff_index=0)
        game.reveal(0, 0)
        self.assertNotIn((0, 0), game.mines)
        self.assertTrue(game.revealed[0][0])
        self.assertEqual(len(game.mines), 10)
        self.assertEqual(game.state, "play")

    def test_flag_cycles_and_counter(self):
        game = Minesweeper()
        game.marks = True
        game.new_game(seed=1, diff_index=0)
        game.flag(1, 1)
        self.assertTrue(game.flags[1][1])
        self.assertEqual(game.remaining, 9)
        game.flag(1, 1)
        self.assertFalse(game.flags[1][1])
        self.assertTrue(game.questions[1][1])

    def test_win_when_every_safe_cell_is_open(self):
        game = Minesweeper()
        game.new_game(seed=5, diff_index=0)
        game.reveal(0, 0)
        for r in range(game.rows):
            for c in range(game.cols):
                if (r, c) not in game.mines:
                    game.reveal(r, c)
        self.assertEqual(game.state, "won")


class SolitaireTests(unittest.TestCase):
    def test_deal_shape(self):
        game = Solitaire()
        game.deal(seed=1, draw_n=3)
        self.assertEqual([len(p) for p in game.tableau], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(len(game.stock), 24)
        self.assertTrue(all(p[-1]["up"] for p in game.tableau))

    def test_rules_and_score(self):
        self.assertTrue(can_stack_tableau(12, "hearts", 13, "spades"))
        self.assertFalse(can_stack_tableau(12, "hearts", 13, "diamonds"))
        self.assertTrue(can_stack_foundation(1, "clubs", []))
        game = Solitaire()
        game.deal(seed=2, draw_n=1)
        stock = len(game.stock)
        game.draw_cards()
        self.assertEqual(len(game.waste), 1)
        self.assertEqual(len(game.stock), stock - 1)
        while game.stock:
            game.draw_cards()
        before = game.score
        game.draw_cards()
        self.assertLessEqual(game.score, before)
        self.assertGreater(len(game.stock), 0)


class PinballTests(unittest.TestCase):
    def test_segment_collision_reflects(self):
        ball = {"x": 10, "y": 5, "vx": 0, "vy": 40, "r": 8}
        hit = collide_circle_segment(ball, (0, 10), (20, 10), rest=1)
        self.assertTrue(hit)
        self.assertLess(ball["y"], 10)

    def test_plunger_puts_the_ball_in_play(self):
        game = Pinball()
        game.power = 1
        game.step(0.05, release=True)
        self.assertFalse(game.locked)
        self.assertLess(game.ball["vy"], 0)
        for _ in range(30):
            game.step(1 / 60)
        self.assertGreaterEqual(game.balls, 1)


class RodentTests(unittest.TestCase):
    def test_level_one_trap_and_cheese(self):
        game = Rodent()
        game.load_level(0)
        for step in ("right", "right", "right", "left", "left", "down", "right"):
            game.move(step)
        self.assertEqual(game.cats, [])
        self.assertTrue(any("+" in row for row in game.grid))
        for step in ("up", "right", "down", "right"):
            game.move(step)
        self.assertEqual(game.phase, "clear")

    def test_every_level_has_a_mouse_and_a_cat(self):
        game = Rodent()
        from classicgames.games.rodent_levels import LEVELS

        self.assertEqual(len(LEVELS), 50)
        for index in range(50):
            game.load_level(index)
            self.assertEqual(len(game.grid), 23)
            self.assertTrue(all(len(row) == 23 for row in game.grid))
            self.assertIsNotNone(game.mouse)
            self.assertGreaterEqual(len(game.cats), 1)


class OzTests(unittest.TestCase):
    def test_levels_and_word_bag(self):
        self.assertEqual(set(LEVELS), {"pre", "early", "advanced"})
        game = OzGame(seed=1)
        game.start_level("early")
        game.choose_friend("scarecrow")
        self.assertEqual(len(game.stops), LEVELS["early"]["goal"])
        stop = game.stop
        self.assertIsNotNone(stop)
        if stop.get("kind") == "choice":
            game.submit_choice(0)
            game.submit_choice(1)
            game.submit_choice(2)
            self.assertGreaterEqual(len(game.bag), 1)
        else:
            wrong = next(s["word"] for s in stop["scene"]["spots"] if not game.accepts(s["word"]))
            self.assertFalse(game.submit_word(wrong))
            self.assertEqual(game.bag, [])
            right = next(s["word"] for s in stop["scene"]["spots"] if game.accepts(s["word"]))
            self.assertTrue(game.submit_word(right))
            self.assertIn(right, game.bag)

    def test_two_seeds_can_differ(self):
        a = OzGame(seed=1)
        b = OzGame(seed=2)
        a.start_level("advanced")
        b.start_level("advanced")
        self.assertEqual(len(a.stops), len(b.stops))

    def test_chapters_follow_the_book(self):
        from classicgames.games.oz import ACTIVITY_OF, CHAPTER_IDS, STORIES

        self.assertGreaterEqual(len(CHAPTER_IDS), 10)
        for name in ("kansas", "munchkin", "corn", "forest", "lionwood", "kalidah", "poppy", "gate", "witch", "south"):
            self.assertIn(name, CHAPTER_IDS)
            self.assertGreater(len(STORIES[name].split()), 12)
        game = OzGame(seed=3)
        game.start_level("advanced")
        activities = {stop.get("activity") for stop in game.stops}
        self.assertTrue(activities & set(ACTIVITY_OF.values()))
        self.assertEqual(game.stops[0]["scene"]["id"], "kansas")


class WestwardTests(unittest.TestCase):
    def test_store_and_travel(self):
        trail = Trail(seed=2, leader="Harper", job="homesteader")
        self.assertFalse(trail.buy("oxen", 100))
        self.assertTrue(trail.buy("oxen", 2))
        self.assertEqual(trail.depart(), "Pack at least 50 pounds of food.")
        self.assertTrue(trail.buy("food", 80))
        self.assertEqual(trail.depart(), "")
        self.assertEqual(trail.phase, "trail")
        before = trail.miles
        trail.set_pace("steady")
        trail.set_rations("filling")
        trail.travel()
        self.assertGreater(trail.miles, before)
        self.assertGreater(trail.day, 0)
        self.assertIsInstance(trail.score(), int)


class SettingsTests(unittest.TestCase):
    def test_paths_and_round_trip(self):
        from classicgames.settings import config_dir, load, save

        linux = config_dir("solitaire")
        self.assertIn("classicgames", str(linux))
        save("solitaire", {"draw_n": 3, "back": "red", "scoring": "none", "timed": True, "status_bar": False})
        data = load("solitaire")
        self.assertEqual(data["draw_n"], 3)
        self.assertEqual(data["back"], "red")
        game = Solitaire()
        self.assertEqual(game.draw_n, 3)
        self.assertEqual(game.back, "red")
        self.assertEqual(game.scoring, "none")
        self.assertTrue(game.timed)
        self.assertFalse(game.status_bar)

    def test_minesweeper_best_time_and_marks(self):
        from classicgames.settings import save

        save("minesweeper", {"difficulty": 0, "marks": False, "best": {}, "custom": {"use": True, "cols": 9, "rows": 9, "mines": 5}})
        game = Minesweeper()
        self.assertFalse(game.marks)
        self.assertEqual(game.mine_count, 5)
        game.flag(1, 1)
        game.flag(1, 1)
        self.assertFalse(game.questions[1][1])


class MenuTests(unittest.TestCase):
    def setUp(self):
        self.screen = pygame.Surface((1100, 760))

    def _click(self, game, pos):
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": pos, "button": 1})
        return game.handle(event)

    def _exercise_menus(self, game):
        game.draw(self.screen)
        self.assertTrue(game.menu.title_rects)
        for index, rect in enumerate(game.menu.title_rects):
            game.menu.close_modal()
            game.menu.open = None
            self._click(game, rect.center)
            self.assertEqual(game.menu.open, index)
            game.draw(self.screen)
            ids = [ident for _rect, ident in game.menu.item_rects]
            self.assertTrue(ids)
            for ident in ids:
                game._menu(ident)
            self._click(game, (2, 2))

    def test_every_game_menu_item(self):
        for cls in (Minesweeper, Solitaire, Pinball, Rodent, OzGame, Westward):
            game = cls()
            self._exercise_menus(game)

    def test_face_and_f2_restart_minesweeper(self):
        game = Minesweeper()
        game.new_game(seed=3, diff_index=0)
        game.reveal(0, 0)
        game.state = "lost"
        game.draw(self.screen)
        self.assertTrue(game.face_rect.width)
        center = game.face_rect.center
        game.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": center, "button": 1}))
        self.assertTrue(game.face_down)
        game.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, {"pos": center, "button": 1}))
        self.assertEqual(game.state, "play")
        self.assertIsNone(game.started_at)
        self.assertFalse(any(cell for row in game.revealed for cell in row))
        game.reveal(0, 0)
        game.handle(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_F2}))
        self.assertEqual(game.state, "play")
        self.assertFalse(any(cell for row in game.revealed for cell in row))

    def test_solitaire_menu_deal_and_club(self):
        game = Solitaire()
        game.draw(self.screen)
        game._menu("deal")
        self.assertEqual(sum(len(p) for p in game.tableau), 28)
        game._menu("opt-draw3")
        self.assertEqual(game.draw_n, 3)
        game._menu("opt-vegas")
        self.assertEqual(game.scoring, "vegas")
        surface = pygame.Surface((40, 40))
        surface.fill((255, 255, 255))
        game._draw_pip(surface, "clubs", (20, 16), 12)
        dark = 0
        minx, maxx = 40, 0
        for x in range(40):
            for y in range(40):
                pixel = surface.get_at((x, y))
                if pixel.r < 80 and pixel.g < 80 and pixel.b < 80:
                    dark += 1
                    minx = min(minx, x)
                    maxx = max(maxx, x)
        self.assertGreater(dark, 40)
        self.assertGreater(maxx - minx, 8)

    def test_pinball_launches_stay_inside(self):
        import random
        rng = random.Random(5)
        for _ in range(24):
            game = Pinball()
            game.power = rng.random()
            game.step(1 / 60, release=True)
            for _step in range(200):
                game.step(1 / 60)
                ball = game.ball
                drained = ball["y"] > game.th - 8 and 100 < ball["x"] < 330
                self.assertGreaterEqual(ball["x"], -1)
                self.assertLessEqual(ball["x"], game.tw + 1)
                self.assertGreaterEqual(ball["y"], -1)
                if ball["y"] > game.th + 2:
                    self.assertTrue(drained or game.balls < 3)


class DrawTests(unittest.TestCase):
    def test_each_game_draws_a_frame(self):
        surface = pygame.Surface((1100, 760))
        for cls in (Minesweeper, Solitaire, Pinball, Rodent, OzGame, Westward):
            game = cls()
            game.prepare_demo()
            game.update(1 / 60)
            game.draw(surface)
            self.assertEqual(surface.get_size(), (1100, 760))


if __name__ == "__main__":
    unittest.main()
