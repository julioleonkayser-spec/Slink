# Tests for Slink. Run with:  python3 -m unittest -v test_slink
import unittest
from types import SimpleNamespace

import slink


def press(game, key_name):
    # Pretend the player pressed a key
    slink.on_key_press(SimpleNamespace(keysym=key_name), game)


def all_cells_inside(border):
    # Every cell inside the arena, as a list
    cells = []
    for row in range(border, slink.ROWS - border):
        for column in range(border, slink.COLUMNS - border):
            cells.append((column, row))
    return cells


def eat_apples(game, count):
    # Pretend the snake ate some apples (the snake stays in the middle)
    for _ in range(count):
        slink.eat_apple(game)
        slink.shrink_if_ready(game)


class TestSnakeStart(unittest.TestCase):
    def test_snake_has_3_cells(self):
        snake = slink.create_snake()
        self.assertEqual(len(snake), 3)

    def test_head_starts_in_the_middle_of_the_board(self):
        snake = slink.create_snake()
        self.assertEqual(snake[0], (slink.COLUMNS // 2, slink.ROWS // 2))

    def test_body_is_to_the_left_of_the_head(self):
        snake = slink.create_snake()
        self.assertEqual(snake, [(10, 10), (9, 10), (8, 10)])

    def test_game_starts_moving_right(self):
        game = slink.create_game()
        self.assertEqual(game["direction"], slink.RIGHT)


class TestMovement(unittest.TestCase):
    def test_moving_right_moves_every_cell_one_step(self):
        snake = slink.create_snake()
        moved = slink.move_snake(snake, slink.RIGHT)
        self.assertEqual(moved, [(11, 10), (10, 10), (9, 10)])

    def test_moving_keeps_the_length(self):
        snake = slink.create_snake()
        moved = slink.move_snake(snake, slink.UP)
        self.assertEqual(len(moved), 3)

    def test_moving_does_not_change_the_old_snake(self):
        snake = slink.create_snake()
        slink.move_snake(snake, slink.RIGHT)
        self.assertEqual(snake, [(10, 10), (9, 10), (8, 10)])


class TestWalls(unittest.TestCase):
    def test_cells_inside_the_board_are_not_walls(self):
        self.assertFalse(slink.hit_wall((0, 0), 0))
        self.assertFalse(slink.hit_wall((19, 19), 0))

    def test_cells_outside_the_board_are_walls(self):
        self.assertTrue(slink.hit_wall((-1, 5), 0))
        self.assertTrue(slink.hit_wall((20, 5), 0))
        self.assertTrue(slink.hit_wall((5, -1), 0))
        self.assertTrue(slink.hit_wall((5, 20), 0))

    def test_with_a_border_of_2_the_outer_2_cells_are_walls(self):
        self.assertTrue(slink.hit_wall((1, 5), 2))     # left wall
        self.assertTrue(slink.hit_wall((18, 5), 2))    # right wall
        self.assertTrue(slink.hit_wall((5, 1), 2))     # top wall
        self.assertTrue(slink.hit_wall((5, 18), 2))    # bottom wall

    def test_with_a_border_of_2_the_cells_next_to_the_wall_are_free(self):
        self.assertFalse(slink.hit_wall((2, 5), 2))
        self.assertFalse(slink.hit_wall((17, 5), 2))
        self.assertFalse(slink.hit_wall((5, 2), 2))
        self.assertFalse(slink.hit_wall((5, 17), 2))


class TestWallDeath(unittest.TestCase):
    def die_at_wall(self, snake, direction):
        # Put the snake next to a wall, point it at the wall and take a step
        game = slink.create_game()
        game["snake"] = snake
        game["direction"] = direction
        slink.step_game(game)
        return game

    def test_hitting_the_right_wall_is_game_over(self):
        game = self.die_at_wall([(19, 10), (18, 10), (17, 10)], slink.RIGHT)
        self.assertFalse(game["running"])

    def test_hitting_the_left_wall_is_game_over(self):
        game = self.die_at_wall([(0, 10), (1, 10), (2, 10)], slink.LEFT)
        self.assertFalse(game["running"])

    def test_hitting_the_top_wall_is_game_over(self):
        game = self.die_at_wall([(10, 0), (10, 1), (10, 2)], slink.UP)
        self.assertFalse(game["running"])

    def test_hitting_the_bottom_wall_is_game_over(self):
        game = self.die_at_wall([(10, 19), (10, 18), (10, 17)], slink.DOWN)
        self.assertFalse(game["running"])

    def test_snake_and_score_stay_the_same_when_it_dies(self):
        snake = [(19, 10), (18, 10), (17, 10)]
        game = self.die_at_wall(snake, slink.RIGHT)
        self.assertEqual(game["snake"], [(19, 10), (18, 10), (17, 10)])
        self.assertEqual(game["score"], 0)

    def test_next_to_a_wall_is_still_safe(self):
        # The head ends on the last column. That is not a wall yet.
        game = slink.create_game()
        game["snake"] = [(18, 10), (17, 10), (16, 10)]
        slink.step_game(game)
        self.assertTrue(game["running"])
        self.assertEqual(game["snake"][0], (19, 10))


class TestSelfCollisionDeath(unittest.TestCase):
    def make_curled_snake(self):
        # The snake is curled up. Moving right puts the head on its own body.
        #   col: 5 6
        #   row 4:   T      T = tail (6,4)
        #   row 5: H B      H = head (5,5), B = (6,5)
        #   row 6: B B      (5,6) and (6,6)
        game = slink.create_game()
        game["snake"] = [(5, 5), (5, 6), (6, 6), (6, 5), (6, 4)]
        game["apple"] = (0, 0)
        game["direction"] = slink.RIGHT
        return game

    def test_hitting_its_own_body_is_game_over(self):
        game = self.make_curled_snake()
        slink.step_game(game)
        self.assertFalse(game["running"])

    def test_snake_stays_the_same_when_it_hits_itself(self):
        game = self.make_curled_snake()
        slink.step_game(game)
        self.assertEqual(game["snake"], [(5, 5), (5, 6), (6, 6), (6, 5), (6, 4)])

    def test_moving_into_the_cell_the_tail_just_left_is_safe(self):
        # Head (5,5) moves right to (6,5), which is the tail.
        # The tail moves away in the same step, so the snake is alive.
        game = slink.create_game()
        game["snake"] = [(5, 5), (5, 6), (6, 6), (6, 5)]
        game["apple"] = (0, 0)
        slink.step_game(game)
        self.assertTrue(game["running"])
        self.assertEqual(game["snake"][0], (6, 5))

    def test_a_growing_snake_cannot_move_into_its_tail(self):
        # When the snake grows, the tail stays, so (6,5) is a body cell
        game = slink.create_game()
        game["snake"] = [(5, 5), (5, 6), (6, 6), (6, 5)]
        game["apple"] = (6, 5)   # impossible in a real game, but it must not pass
        slink.step_game(game)
        self.assertFalse(game["running"])

    def test_a_normal_move_does_not_end_the_game(self):
        game = slink.create_game()
        slink.step_game(game)
        self.assertTrue(game["running"])


class TestGameOver(unittest.TestCase):
    def test_nothing_moves_after_game_over(self):
        game = slink.create_game()
        game["running"] = False
        before = list(game["snake"])
        slink.step_game(game)
        self.assertEqual(game["snake"], before)

    def test_message_says_game_over_and_the_final_score(self):
        title, score_line = slink.game_over_message(7)
        self.assertEqual(title, "Game Over")
        self.assertEqual(score_line, "Final score: 7")


class TestShrinkByApples(unittest.TestCase):
    def test_new_game_starts_with_no_wall(self):
        game = slink.create_game()
        self.assertEqual(game["border"], 0)
        self.assertEqual(game["moves"], 0)

    def test_smallest_arena_is_10_by_10(self):
        self.assertEqual(slink.COLUMNS - 2 * slink.MAX_BORDER, 10)
        self.assertEqual(slink.ROWS - 2 * slink.MAX_BORDER, 10)

    def test_wall_does_not_close_before_4_apples(self):
        game = slink.create_game()
        eat_apples(game, slink.APPLES_PER_SHRINK - 1)
        self.assertEqual(game["border"], 0)

    def test_wall_closes_after_4_apples(self):
        game = slink.create_game()
        eat_apples(game, slink.APPLES_PER_SHRINK)
        self.assertEqual(game["border"], 1)

    def test_wall_closes_again_after_8_apples(self):
        game = slink.create_game()
        eat_apples(game, slink.APPLES_PER_SHRINK * 2)
        self.assertEqual(game["border"], 2)

    def test_eating_the_4th_apple_in_the_game_closes_the_wall(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1
        game["apple"] = (11, 10)   # right in front of the head
        slink.step_game(game)
        self.assertEqual(game["border"], 1)
        self.assertTrue(game["running"])

    def test_time_alone_does_not_close_the_wall(self):
        game = slink.create_game()
        game["apple"] = (0, 0)
        for _ in range(500):
            game["snake"] = slink.create_snake()   # keep it away from the wall
            slink.step_game(game)
        self.assertEqual(game["border"], 0)

    def test_arena_stops_shrinking_at_10_by_10(self):
        game = slink.create_game()   # snake is in the middle, safe from the wall
        eat_apples(game, 200)
        self.assertEqual(game["border"], slink.MAX_BORDER)
        self.assertTrue(game["running"])
        self.assertIsNotNone(game["apple"])

    def make_game_with_tail_in_the_ring(self):
        # The 4th apple is eaten, but the tail (1, 0) is still in the top row
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1
        game["snake"] = [(2, 1), (1, 1), (1, 0), (0, 0)]
        game["apple"] = (3, 1)
        slink.step_game(game)   # eats the apple
        return game

    def test_wall_waits_while_the_body_is_in_the_ring(self):
        game = self.make_game_with_tail_in_the_ring()
        self.assertEqual(game["score"], slink.APPLES_PER_SHRINK)
        self.assertEqual(game["border"], 0)        # the wall waits
        self.assertTrue(game["running"])           # the snake is alive
        self.assertTrue(slink.warning_is_active(game))   # still flashing

    def test_wall_closes_when_the_whole_snake_has_left_the_ring(self):
        game = self.make_game_with_tail_in_the_ring()
        slink.step_game(game)   # the snake grew, so 2 moves are needed
        self.assertEqual(game["border"], 0)        # (1, 0) is still in the ring
        slink.step_game(game)   # now the tail leaves the top row
        self.assertEqual(game["border"], 1)
        self.assertTrue(game["running"])

    def test_waiting_shrinks_are_not_lost(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK * 2   # 2 shrinks are owed
        game["apple"] = (0, 0)
        slink.step_game(game)
        slink.step_game(game)
        self.assertEqual(game["border"], 2)


class TestShrinkingWallDeath(unittest.TestCase):
    def test_snake_on_the_edge_is_caught_by_the_wall(self):
        game = slink.create_game()
        game["snake"] = [(0, 5), (0, 6), (0, 7)]   # along the left edge
        slink.shrink_arena(game)
        self.assertFalse(game["running"])

    def test_snake_dies_if_only_its_tail_is_caught(self):
        game = slink.create_game()
        game["snake"] = [(3, 5), (2, 5), (1, 5), (0, 5)]   # tail on the edge
        slink.shrink_arena(game)
        self.assertFalse(game["running"])

    def test_snake_one_cell_inside_the_new_wall_is_safe(self):
        game = slink.create_game()
        game["snake"] = [(1, 5), (2, 5), (3, 5)]
        slink.shrink_arena(game)
        self.assertTrue(game["running"])

    def test_snake_dies_when_it_moves_into_the_new_wall(self):
        game = slink.create_game()
        game["border"] = 3
        game["snake"] = [(3, 10), (4, 10), (5, 10)]   # head next to the wall
        game["direction"] = slink.LEFT
        slink.step_game(game)
        self.assertFalse(game["running"])

    def test_snake_can_move_up_to_the_new_wall(self):
        game = slink.create_game()
        game["border"] = 3
        game["snake"] = [(4, 10), (5, 10), (6, 10)]
        game["apple"] = (10, 5)
        game["direction"] = slink.LEFT
        slink.step_game(game)
        self.assertTrue(game["running"])
        self.assertEqual(game["snake"][0], (3, 10))


class TestSpeed(unittest.TestCase):
    def test_game_starts_at_the_slow_speed(self):
        self.assertEqual(slink.speed_for_score(0), slink.START_SPEED_MS)

    def test_speed_stays_the_same_before_the_next_speed_up(self):
        score = slink.APPLES_PER_SPEED_UP - 1
        self.assertEqual(slink.speed_for_score(score), slink.START_SPEED_MS)

    def test_snake_gets_a_little_faster_every_few_apples(self):
        score = slink.APPLES_PER_SPEED_UP
        faster = slink.START_SPEED_MS - slink.SPEED_STEP_MS
        self.assertEqual(slink.speed_for_score(score), faster)

    def test_speed_never_goes_past_the_limit(self):
        self.assertEqual(slink.speed_for_score(1000), slink.FASTEST_SPEED_MS)

    def test_speed_never_gets_slower(self):
        for score in range(200):
            self.assertLessEqual(slink.speed_for_score(score + 1),
                                 slink.speed_for_score(score))


class TestWarning(unittest.TestCase):
    def test_no_warning_at_the_start(self):
        game = slink.create_game()
        self.assertFalse(slink.warning_is_active(game))

    def test_warning_when_the_next_apple_closes_the_wall(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1          # 3 apples
        self.assertTrue(slink.warning_is_active(game))
        game["score"] = slink.APPLES_PER_SHRINK * 2 - 1      # 7 apples
        self.assertTrue(slink.warning_is_active(game))

    def test_no_warning_right_after_a_shrink(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK
        game["border"] = 1
        self.assertFalse(slink.warning_is_active(game))

    def test_no_warning_when_the_arena_is_at_its_smallest(self):
        game = slink.create_game()
        game["border"] = slink.MAX_BORDER
        game["score"] = slink.APPLES_PER_SHRINK - 1
        self.assertFalse(slink.warning_is_active(game))

    def test_flash_turns_on_and_off(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1
        game["moves"] = 0
        self.assertTrue(slink.flash_is_on(game))
        game["moves"] = slink.FLASH_MOVES
        self.assertFalse(slink.flash_is_on(game))
        game["moves"] = 2 * slink.FLASH_MOVES
        self.assertTrue(slink.flash_is_on(game))

    def test_flashing_cells_are_the_ring_that_becomes_wall(self):
        for border in (0, 3):
            ring = set(all_cells_inside(border)) - set(all_cells_inside(border + 1))
            self.assertEqual(set(slink.cells_about_to_become_wall(border)), ring)

    def test_snake_can_cross_the_flashing_cells(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1   # warning is on
        game["snake"] = [(1, 10), (2, 10), (3, 10)]
        game["apple"] = (10, 5)
        game["direction"] = slink.LEFT
        slink.step_game(game)                         # head moves to (0, 10)
        self.assertIn((0, 10), slink.cells_about_to_become_wall(0))
        self.assertTrue(game["running"])

    def test_flash_pauses_at_game_over(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1
        game["moves"] = 5
        game["running"] = False
        slink.step_game(game)
        self.assertEqual(game["moves"], 5)

    def test_warning_resets_on_restart(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1
        press(game, "r")
        self.assertFalse(slink.warning_is_active(game))

    def test_warning_stops_after_the_shrink(self):
        game = slink.create_game()
        eat_apples(game, slink.APPLES_PER_SHRINK)
        self.assertEqual(game["border"], 1)
        self.assertFalse(slink.warning_is_active(game))


class TestFairApples(unittest.TestCase):
    def test_apple_that_closes_the_wall_is_never_in_the_flashing_ring(self):
        for _ in range(200):
            game = slink.create_game()
            eat_apples(game, slink.APPLES_PER_SHRINK - 1)   # warning is on now
            ring = slink.cells_about_to_become_wall(game["border"])
            self.assertNotIn(game["apple"], ring)

    def test_apple_that_closes_the_wall_leaves_room_to_turn(self):
        # At least 1 free cell between the apple and the new wall
        for _ in range(200):
            game = slink.create_game()
            eat_apples(game, slink.APPLES_PER_SHRINK - 1)
            self.assertFalse(slink.hit_wall(game["apple"], game["border"] + 2))

    def test_apple_after_a_shrink_is_inside_the_new_arena(self):
        for _ in range(200):
            game = slink.create_game()
            eat_apples(game, slink.APPLES_PER_SHRINK)
            self.assertFalse(slink.hit_wall(game["apple"], game["border"]))
            self.assertNotIn(game["apple"], game["snake"])

    def test_apple_still_appears_when_the_safe_area_is_full(self):
        game = slink.create_game()
        game["score"] = slink.APPLES_PER_SHRINK - 1   # warning is on
        game["snake"] = all_cells_inside(2)          # snake fills the safe area
        game["apple"] = slink.new_apple(game)
        self.assertIsNotNone(game["apple"])
        self.assertNotIn(game["apple"], game["snake"])

    def test_new_apples_only_appear_inside_the_arena(self):
        snake = slink.create_snake()
        for _ in range(300):
            apple = slink.create_apple(snake, 5)
            self.assertFalse(slink.hit_wall(apple, 5))

    def test_apple_uses_the_last_free_cell_in_the_arena(self):
        border = slink.MAX_BORDER
        inside = all_cells_inside(border)
        free_cell = inside[0]
        snake = inside[1:]   # the snake covers every other cell inside
        self.assertEqual(slink.create_apple(snake, border), free_cell)


class TestRestart(unittest.TestCase):
    def make_dead_game(self):
        # A game that was played: score 5, a longer snake, and then it died
        game = slink.create_game()
        game["snake"] = [(19, 10), (18, 10), (17, 10), (16, 10), (15, 10)]
        game["score"] = 5
        game["direction"] = slink.RIGHT
        slink.step_game(game)   # hits the wall
        return game

    def test_the_dead_game_really_is_over(self):
        game = self.make_dead_game()
        self.assertFalse(game["running"])

    def test_r_key_restarts_the_game(self):
        game = self.make_dead_game()
        press(game, "r")
        self.assertTrue(game["running"])

    def test_capital_r_also_restarts_the_game(self):
        game = self.make_dead_game()
        press(game, "R")
        self.assertTrue(game["running"])

    def test_restart_puts_the_snake_back_at_the_start(self):
        game = self.make_dead_game()
        press(game, "r")
        self.assertEqual(game["snake"], [(10, 10), (9, 10), (8, 10)])

    def test_restart_sets_the_score_back_to_0(self):
        game = self.make_dead_game()
        press(game, "r")
        self.assertEqual(game["score"], 0)

    def test_restart_makes_the_snake_move_right_again(self):
        game = self.make_dead_game()
        game["direction_queue"] = [slink.UP]
        press(game, "r")
        self.assertEqual(game["direction"], slink.RIGHT)
        self.assertEqual(game["direction_queue"], [])

    def test_restart_gives_an_apple_not_on_the_snake(self):
        game = self.make_dead_game()
        press(game, "r")
        self.assertIsNotNone(game["apple"])
        self.assertNotIn(game["apple"], game["snake"])

    def test_restart_opens_the_arena_and_slows_down_again(self):
        game = self.make_dead_game()
        game["border"] = 4
        game["score"] = 30
        game["moves"] = 50
        press(game, "r")
        self.assertEqual(game["border"], 0)
        self.assertEqual(game["moves"], 0)
        self.assertEqual(slink.speed_for_score(game["score"]), slink.START_SPEED_MS)

    def test_restart_keeps_the_same_game_dictionary(self):
        # The window keeps using the same dictionary, so it must be changed in place
        game = self.make_dead_game()
        same_game = game
        press(game, "r")
        self.assertIs(game, same_game)

    def test_restart_has_the_same_information_as_a_new_game(self):
        game = self.make_dead_game()
        press(game, "r")
        self.assertEqual(set(game.keys()), set(slink.create_game().keys()))

    def test_restart_also_works_in_the_middle_of_a_game(self):
        game = slink.create_game()
        game["score"] = 3
        slink.step_game(game)
        press(game, "r")
        self.assertEqual(game["score"], 0)
        self.assertEqual(game["snake"], [(10, 10), (9, 10), (8, 10)])

    def test_the_game_can_be_played_again_after_restart(self):
        game = self.make_dead_game()
        press(game, "r")
        slink.step_game(game)
        self.assertTrue(game["running"])
        self.assertEqual(game["snake"][0], (11, 10))


class TestKeys(unittest.TestCase):
    def test_up_key_adds_a_turn_to_the_queue(self):
        game = slink.create_game()
        press(game, "Up")
        self.assertEqual(game["direction_queue"], [slink.UP])

    def test_snake_cannot_turn_back_on_itself(self):
        game = slink.create_game()   # moving right
        press(game, "Left")
        self.assertEqual(game["direction_queue"], [])

    def test_other_keys_are_ignored(self):
        game = slink.create_game()
        press(game, "a")
        self.assertEqual(game["direction_queue"], [])
        self.assertTrue(game["running"])

    def test_same_direction_is_not_added(self):
        game = slink.create_game()   # moving right
        press(game, "Right")
        self.assertEqual(game["direction_queue"], [])

    def test_fast_turns_are_not_lost(self):
        game = slink.create_game()
        game["apple"] = (0, 0)
        press(game, "Up")     # two keys before the snake moves
        press(game, "Left")
        slink.step_game(game)
        self.assertEqual(game["snake"][0], (10, 9))   # went up
        slink.step_game(game)
        self.assertEqual(game["snake"][0], (9, 9))    # then left
        self.assertTrue(game["running"])

    def test_one_turn_is_used_per_move(self):
        game = slink.create_game()
        game["apple"] = (0, 0)
        press(game, "Up")
        press(game, "Left")
        slink.step_game(game)
        self.assertEqual(game["direction_queue"], [slink.LEFT])

    def test_queue_cannot_make_the_snake_turn_back(self):
        game = slink.create_game()   # moving right
        press(game, "Up")
        press(game, "Down")          # opposite of the planned Up
        self.assertEqual(game["direction_queue"], [slink.UP])

    def test_queue_has_a_limit(self):
        game = slink.create_game()
        for key in ("Up", "Left", "Down", "Right"):
            press(game, key)
        self.assertEqual(len(game["direction_queue"]), slink.MAX_QUEUED_TURNS)


class TestApple(unittest.TestCase):
    def test_apple_is_inside_the_board(self):
        for _ in range(200):
            apple = slink.create_apple(slink.create_snake(), 0)
            self.assertFalse(slink.hit_wall(apple, 0))

    def test_apple_never_spawns_on_the_snake(self):
        snake = slink.create_snake()
        for _ in range(500):
            apple = slink.create_apple(snake, 0)
            self.assertNotIn(apple, snake)

    def test_apple_only_spawns_in_the_free_cells(self):
        # A snake that fills the board except for 3 free cells
        free = [(0, 0), (5, 5), (19, 19)]
        snake = []
        for cell in all_cells_inside(0):
            if cell not in free:
                snake.append(cell)
        for _ in range(200):
            self.assertIn(slink.create_apple(snake, 0), free)

    def test_no_apple_when_the_board_is_full(self):
        snake = all_cells_inside(0)
        self.assertIsNone(slink.create_apple(snake, 0))

    def test_new_game_has_an_apple_not_on_the_snake(self):
        game = slink.create_game()
        self.assertIsNotNone(game["apple"])
        self.assertNotIn(game["apple"], game["snake"])


class TestEating(unittest.TestCase):
    def make_game_with_apple_ahead(self):
        # Snake moves right and the apple is right in front of the head
        game = slink.create_game()
        game["apple"] = (11, 10)
        return game

    def test_eating_an_apple_grows_the_snake_by_1(self):
        game = self.make_game_with_apple_ahead()
        slink.step_game(game)
        self.assertEqual(len(game["snake"]), 4)
        self.assertEqual(game["snake"], [(11, 10), (10, 10), (9, 10), (8, 10)])

    def test_eating_an_apple_adds_1_to_the_score(self):
        game = self.make_game_with_apple_ahead()
        slink.step_game(game)
        self.assertEqual(game["score"], 1)

    def test_eating_an_apple_makes_a_new_apple_somewhere_else(self):
        game = self.make_game_with_apple_ahead()
        slink.step_game(game)
        self.assertNotEqual(game["apple"], (11, 10))
        self.assertNotIn(game["apple"], game["snake"])

    def test_moving_without_an_apple_changes_nothing_else(self):
        game = slink.create_game()
        game["apple"] = (0, 0)   # far away from the snake
        slink.step_game(game)
        self.assertEqual(len(game["snake"]), 3)
        self.assertEqual(game["score"], 0)
        self.assertEqual(game["apple"], (0, 0))

    def test_score_goes_up_by_1_for_each_apple(self):
        game = self.make_game_with_apple_ahead()
        slink.step_game(game)                # eats the first apple
        game["apple"] = (12, 10)             # put the next apple in front
        slink.step_game(game)                # eats the second apple
        self.assertEqual(game["score"], 2)
        self.assertEqual(len(game["snake"]), 5)


class TestDrawingHelpers(unittest.TestCase):
    def test_cell_center_is_the_middle_of_the_cell(self):
        self.assertEqual(slink.cell_center((0, 0)), (15, 15))
        self.assertEqual(slink.cell_center((2, 1)), (75, 45))

    def test_eyes_are_in_front_for_every_direction(self):
        head = (10, 10)
        center_x, center_y = slink.cell_center(head)
        for dx, dy in (slink.LEFT, slink.RIGHT, slink.UP, slink.DOWN):
            for eye_x, eye_y in slink.eye_positions(head, (dx, dy)):
                # Moving toward the front makes this number positive
                self.assertGreater((eye_x - center_x) * dx + (eye_y - center_y) * dy, 0)

    def test_the_two_eyes_are_on_different_sides(self):
        center_x, center_y = slink.cell_center((10, 10))
        eye_1, eye_2 = slink.eye_positions((10, 10), slink.RIGHT)
        self.assertEqual(eye_1[0], eye_2[0])              # same distance in front
        self.assertLess(min(eye_1[1], eye_2[1]), center_y)     # one above
        self.assertGreater(max(eye_1[1], eye_2[1]), center_y)  # one below

    def test_eyes_stay_inside_the_head(self):
        center_x, center_y = slink.cell_center((10, 10))
        for direction in (slink.LEFT, slink.RIGHT, slink.UP, slink.DOWN):
            for eye_x, eye_y in slink.eye_positions((10, 10), direction):
                distance = ((eye_x - center_x) ** 2 + (eye_y - center_y) ** 2) ** 0.5
                self.assertLess(distance + slink.EYE_RADIUS, slink.HEAD_RADIUS)


if __name__ == "__main__":
    unittest.main()
