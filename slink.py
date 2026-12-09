# Slink - Step 9: fair shrinking, faster game, no lost turns
import random
import tkinter as tk

# --- Settings for the board ---
CELL_SIZE = 30          # each cell is 30 x 30 pixels
COLUMNS = 20            # number of cells from left to right
ROWS = 20               # number of cells from top to bottom

BOARD_WIDTH = COLUMNS * CELL_SIZE    # 600 pixels
BOARD_HEIGHT = ROWS * CELL_SIZE      # 600 pixels

BOARD_COLOR = "#eef3e2"     # light green-gray
BOARD_COLOR_2 = "#e4ebd5"   # a little darker, for the checkerboard

# --- Settings for the snake and the apple ---
SNAKE_COLOR = "#16a34a"         # green body
SNAKE_HEAD_COLOR = "#14532d"    # darker green, so the head stands out
EYE_COLOR = "#ffffff"           # white of the eyes
PUPIL_COLOR = "#111111"         # black middle of the eyes
APPLE_COLOR = "#e11d2e"         # bright red
APPLE_SHINE_COLOR = "#ff8a8a"   # light spot that makes the apple look round
STEM_COLOR = "#7c4a1e"          # brown
LEAF_COLOR = "#22c55e"          # green
START_LENGTH = 3                # the snake starts with 3 cells

# --- Sizes for drawing (in pixels) ---
BODY_RADIUS = 12    # the body is 24 pixels thick
HEAD_RADIUS = 14    # the head is a bit bigger than the body
EYE_RADIUS = 4
PUPIL_RADIUS = 2
APPLE_RADIUS = 10

# --- Settings for the speed (time between two moves, in milliseconds) ---
START_SPEED_MS = 140      # speed at the start
FASTEST_SPEED_MS = 70     # the snake never gets faster than this
SPEED_STEP_MS = 5         # how much faster it gets each time
APPLES_PER_SPEED_UP = 2   # it gets faster every 2 apples

# --- Settings for the shrinking arena ---
WALL_COLOR = "#6b7280"    # dark gray for the wall that closes in
APPLES_PER_SHRINK = 4     # the wall closes in by 1 cell every 4 apples
MIN_ARENA_SIZE = 10       # the arena never gets smaller than 10 x 10 cells
MAX_BORDER = (min(COLUMNS, ROWS) - MIN_ARENA_SIZE) // 2   # = 5 cells

# --- Settings for the warning before a shrink ---
WARNING_COLOR = "#fca5a5"   # light red
FLASH_MOVES = 2             # the warning is on for 2 moves, then off for 2

# --- Settings for the Game Over message ---
TEXT_COLOR = "#222222"
HINT_COLOR = "#666666"
MESSAGE_BOX_COLOR = "#ffffff"
SHADOW_COLOR = "#9ca3af"     # gray shadow under the message box
MESSAGE_BOX_WIDTH = 340
MESSAGE_BOX_HEIGHT = 160

# Directions: (how many columns to move, how many rows to move)
LEFT = (-1, 0)
RIGHT = (1, 0)
UP = (0, -1)
DOWN = (0, 1)

# Which arrow key gives which direction
KEY_DIRECTIONS = {"Left": LEFT, "Right": RIGHT, "Up": UP, "Down": DOWN}

# How many turns the game remembers when you press keys very fast
MAX_QUEUED_TURNS = 3

# The keys that restart the game (small and capital R)
RESTART_KEYS = ("r", "R")


def cell_to_pixel(column, row):
    # Turn a cell (column, row) into the pixel position of its top-left corner
    x = column * CELL_SIZE
    y = row * CELL_SIZE
    return x, y


def cell_center(cell):
    # The pixel in the middle of a cell
    x, y = cell_to_pixel(cell[0], cell[1])
    return x + CELL_SIZE // 2, y + CELL_SIZE // 2


def eye_positions(head, direction):
    # Where the two eyes go: a bit toward the front of the head,
    # one on each side. (-dy, dx) is the direction turned to the side.
    center_x, center_y = cell_center(head)
    dx, dy = direction
    forward = 5   # pixels toward the front
    side = 6      # pixels to each side
    eye_1 = (center_x + dx * forward - dy * side,
             center_y + dy * forward + dx * side)
    eye_2 = (center_x + dx * forward + dy * side,
             center_y + dy * forward - dx * side)
    return eye_1, eye_2


def create_snake():
    # The snake is a list of cells. The first cell is the head.
    # The head starts in the middle and the body goes to the left.
    head_column = COLUMNS // 2
    head_row = ROWS // 2
    snake = []
    for i in range(START_LENGTH):
        snake.append((head_column - i, head_row))
    return snake


def create_apple(snake, border):
    # Pick a random cell inside the border that is not on the snake
    free_cells = []
    for row in range(border, ROWS - border):
        for column in range(border, COLUMNS - border):
            if (column, row) not in snake:
                free_cells.append((column, row))
    if not free_cells:
        return None   # there is no free cell
    return random.choice(free_cells)


def next_head(snake, direction):
    # The cell the head will move into
    head_column, head_row = snake[0]
    return (head_column + direction[0], head_row + direction[1])


def move_snake(snake, direction):
    # Add a new head in front and remove the last cell of the tail
    return [next_head(snake, direction)] + snake[:-1]


def grow_snake(snake, direction):
    # Add a new head in front and keep the tail, so the snake gets 1 longer
    return [next_head(snake, direction)] + snake


def hit_wall(cell, border):
    # True if the cell is outside the arena.
    # border = how many cells the wall has closed in on each side.
    column, row = cell
    return (column < border or column >= COLUMNS - border
            or row < border or row >= ROWS - border)


def snake_caught_by_wall(snake, border):
    # True if any part of the snake is inside the wall
    for cell in snake:
        if hit_wall(cell, border):
            return True
    return False


def is_opposite(direction_a, direction_b):
    # True if the two directions point against each other (left and right)
    return (direction_a[0] == -direction_b[0]
            and direction_a[1] == -direction_b[1])


def speed_for_score(score):
    # Time between two moves. It gets shorter (faster) every few apples.
    speed_ups = score // APPLES_PER_SPEED_UP
    speed = START_SPEED_MS - speed_ups * SPEED_STEP_MS
    return max(speed, FASTEST_SPEED_MS)   # but never faster than the limit


def create_game():
    # All the information about the game is kept in one dictionary
    snake = create_snake()
    return {
        "snake": snake,
        "apple": create_apple(snake, 0),
        "score": 0,
        "direction": RIGHT,        # the direction of the last move
        "direction_queue": [],     # turns the player pressed, used one per move
        "running": True,
        "border": 0,               # how far the wall has closed in (cells)
        "moves": 0,                # how many moves the snake made (for the flash)
    }


def restart_game(game):
    # Start again from the beginning. We change the same dictionary
    # (instead of making a new one) so the rest of the program keeps using it.
    game.clear()
    game.update(create_game())


def target_border(score):
    # How far the wall should have closed in for this score
    return min(score // APPLES_PER_SHRINK, MAX_BORDER)


def warning_is_active(game):
    # True when the wall wants to close in: now (it is waiting for the
    # snake to leave the ring) or after the next apple
    return target_border(game["score"] + 1) > game["border"]


def flash_is_on(game):
    # The warning blinks: FLASH_MOVES on, FLASH_MOVES off, and so on
    if not warning_is_active(game):
        return False
    return (game["moves"] // FLASH_MOVES) % 2 == 0


def cells_about_to_become_wall(border):
    # The ring of cells just inside the wall: they are wall after the next shrink
    cells = []
    for row in range(border, ROWS - border):
        for column in range(border, COLUMNS - border):
            if hit_wall((column, row), border + 1):
                cells.append((column, row))
    return cells


def new_apple(game):
    # Make the next apple. When the next apple closes the wall in, keep it
    # out of the flashing ring AND one more cell away from it, so the snake
    # still has room to turn after the wall moves.
    spawn_border = game["border"]
    if warning_is_active(game):
        spawn_border = game["border"] + 2

    apple = create_apple(game["snake"], spawn_border)
    if apple is None:
        # The safe area is full of snake: use the whole arena instead
        apple = create_apple(game["snake"], game["border"])
    return apple


def shrink_arena(game):
    # Close the wall in by one cell on all four sides
    if game["border"] >= MAX_BORDER:
        return   # the arena is already as small as it can get

    game["border"] += 1

    if snake_caught_by_wall(game["snake"], game["border"]):
        game["running"] = False   # the wall closed in on the snake


def shrink_if_ready(game):
    # Close the wall in when enough apples were eaten,
    # but only when no part of the snake is in the red ring
    if game["border"] >= target_border(game["score"]):
        return   # not enough apples yet
    if snake_caught_by_wall(game["snake"], game["border"] + 1):
        return   # part of the snake is still in the ring: wait (and keep flashing)
    shrink_arena(game)


def eat_apple(game):
    # Add 1 to the score and make a new apple
    game["score"] += 1
    game["apple"] = new_apple(game)


def take_next_direction(game):
    # Use the oldest turn in the queue (if there is one) for this move
    if game["direction_queue"]:
        game["direction"] = game["direction_queue"].pop(0)


def move_and_eat(game):
    # Move the snake one cell, check for crashes, and eat the apple
    take_next_direction(game)
    new_head = next_head(game["snake"], game["direction"])

    if hit_wall(new_head, game["border"]):
        game["running"] = False   # the snake hit a wall: game over
        return

    # Make the new snake (longer if it eats the apple)
    ate_apple = (new_head == game["apple"])
    if ate_apple:
        new_snake = grow_snake(game["snake"], game["direction"])
    else:
        new_snake = move_snake(game["snake"], game["direction"])

    # The head must not be on the body (new_snake[1:] is the body)
    if new_head in new_snake[1:]:
        game["running"] = False   # the snake hit itself: game over
        return

    game["snake"] = new_snake
    if ate_apple:
        eat_apple(game)


def step_game(game):
    # One step of the game rules (no drawing here)
    if not game["running"]:
        return   # the game is over, nothing moves

    move_and_eat(game)
    if game["running"]:
        shrink_if_ready(game)
        game["moves"] += 1


def on_key_press(event, game):
    # Called when the player presses a key
    if event.keysym in RESTART_KEYS:
        restart_game(game)
        return

    new_direction = KEY_DIRECTIONS.get(event.keysym)
    if new_direction is None:
        return   # not an arrow key, ignore it

    queue = game["direction_queue"]
    if len(queue) >= MAX_QUEUED_TURNS:
        return   # the queue is full

    # Compare with the last planned direction, not only the current one,
    # so two fast presses can never turn the snake back on itself
    if queue:
        last_direction = queue[-1]
    else:
        last_direction = game["direction"]
    if new_direction == last_direction:
        return   # already going that way
    if is_opposite(new_direction, last_direction):
        return   # the snake can't turn back on itself
    queue.append(new_direction)


def game_over_message(score):
    # The two lines of text shown when the game is over
    return "Game Over", f"Final score: {score}"


def draw_board(canvas):
    # Draw a soft checkerboard: every other cell is a little darker
    for row in range(ROWS):
        for column in range(COLUMNS):
            x, y = cell_to_pixel(column, row)
            color = BOARD_COLOR
            if (column + row) % 2 == 1:
                color = BOARD_COLOR_2
            canvas.create_rectangle(
                x, y, x + CELL_SIZE, y + CELL_SIZE, fill=color, outline=""
            )


def draw_circle(canvas, x, y, radius, color, tag):
    # Draw a filled circle with its middle at (x, y)
    canvas.create_oval(
        x - radius, y - radius, x + radius, y + radius,
        fill=color, outline="", tags=tag
    )


def draw_walls(canvas, border):
    # Draw the wall as 4 gray strips: top, bottom, left and right
    canvas.delete("wall")
    if border == 0:
        return   # no wall yet

    thickness = border * CELL_SIZE
    strips = [
        (0, 0, BOARD_WIDTH, thickness),                             # top
        (0, BOARD_HEIGHT - thickness, BOARD_WIDTH, BOARD_HEIGHT),   # bottom
        (0, 0, thickness, BOARD_HEIGHT),                            # left
        (BOARD_WIDTH - thickness, 0, BOARD_WIDTH, BOARD_HEIGHT),    # right
    ]
    for x1, y1, x2, y2 in strips:
        canvas.create_rectangle(
            x1, y1, x2, y2, fill=WALL_COLOR, outline="", tags="wall"
        )


def draw_warning(canvas, game):
    # Color the cells that are about to become wall, while the flash is on
    canvas.delete("warning")
    if not flash_is_on(game):
        return
    for column, row in cells_about_to_become_wall(game["border"]):
        x, y = cell_to_pixel(column, row)
        canvas.create_rectangle(
            x, y, x + CELL_SIZE, y + CELL_SIZE,
            fill=WARNING_COLOR, outline="", tags="warning"
        )


def draw_snake_body(canvas, snake):
    # Fill the space between every two cells that touch,
    # so the body looks like one smooth tube
    for i in range(len(snake) - 1):
        x1, y1 = cell_center(snake[i])
        x2, y2 = cell_center(snake[i + 1])
        canvas.create_rectangle(
            min(x1, x2) - BODY_RADIUS, min(y1, y2) - BODY_RADIUS,
            max(x1, x2) + BODY_RADIUS, max(y1, y2) + BODY_RADIUS,
            fill=SNAKE_COLOR, outline="", tags="snake"
        )
    # A round piece on every cell, so the corners and the tail are round
    for cell in snake[1:]:
        x, y = cell_center(cell)
        draw_circle(canvas, x, y, BODY_RADIUS, SNAKE_COLOR, "snake")


def draw_snake_head(canvas, head, direction):
    # A bigger, darker circle with two eyes that look where the snake goes
    x, y = cell_center(head)
    draw_circle(canvas, x, y, HEAD_RADIUS, SNAKE_HEAD_COLOR, "snake")
    dx, dy = direction
    for eye_x, eye_y in eye_positions(head, direction):
        draw_circle(canvas, eye_x, eye_y, EYE_RADIUS, EYE_COLOR, "snake")
        # The pupil sits a little forward, so the eye "looks" ahead
        draw_circle(canvas, eye_x + dx, eye_y + dy, PUPIL_RADIUS,
                    PUPIL_COLOR, "snake")


def draw_snake(canvas, snake, direction):
    # Remove the old snake, then draw the body and then the head on top
    canvas.delete("snake")
    draw_snake_body(canvas, snake)
    draw_snake_head(canvas, snake[0], direction)


def draw_stem_and_leaf(canvas, x, top):
    # A short brown stem with a small green leaf next to it
    canvas.create_line(
        x, top + 2, x + 2, top - 5,
        fill=STEM_COLOR, width=3, tags="apple"
    )
    canvas.create_oval(
        x + 2, top - 6, x + 11, top - 1,
        fill=LEAF_COLOR, outline="", tags="apple"
    )


def draw_apple(canvas, apple):
    # Remove the old apple, then draw a round red apple with a shine,
    # a stem and a leaf
    canvas.delete("apple")
    if apple is None:
        return
    x, y = cell_center(apple)
    y = y + 2   # move the apple down a little to make room for the stem
    draw_circle(canvas, x, y, APPLE_RADIUS, APPLE_COLOR, "apple")
    draw_circle(canvas, x - 4, y - 4, 3, APPLE_SHINE_COLOR, "apple")
    draw_stem_and_leaf(canvas, x, y - APPLE_RADIUS)


def draw_game_over(canvas, game):
    # Show the Game Over message in the middle, or hide it while playing
    if game["running"]:
        canvas.delete("game_over")
        return
    if canvas.find_withtag("game_over"):
        canvas.tag_raise("game_over")   # already there: keep it on top
        return

    middle_x = BOARD_WIDTH // 2
    middle_y = BOARD_HEIGHT // 2
    title, score_line = game_over_message(game["score"])

    # A gray shadow, a white box on top so the text is easy to read,
    # then the three lines of text
    canvas.create_rectangle(
        middle_x - MESSAGE_BOX_WIDTH // 2 + 6, middle_y - MESSAGE_BOX_HEIGHT // 2 + 6,
        middle_x + MESSAGE_BOX_WIDTH // 2 + 6, middle_y + MESSAGE_BOX_HEIGHT // 2 + 6,
        fill=SHADOW_COLOR, outline="", tags="game_over"
    )
    canvas.create_rectangle(
        middle_x - MESSAGE_BOX_WIDTH // 2, middle_y - MESSAGE_BOX_HEIGHT // 2,
        middle_x + MESSAGE_BOX_WIDTH // 2, middle_y + MESSAGE_BOX_HEIGHT // 2,
        fill=MESSAGE_BOX_COLOR, outline=TEXT_COLOR, width=2, tags="game_over"
    )
    canvas.create_text(
        middle_x, middle_y - 35, text=title,
        font=("Helvetica", 36, "bold"), fill=APPLE_COLOR, tags="game_over"
    )
    canvas.create_text(
        middle_x, middle_y + 15, text=score_line,
        font=("Helvetica", 20), fill=TEXT_COLOR, tags="game_over"
    )
    canvas.create_text(
        middle_x, middle_y + 55, text="Press R to restart",
        font=("Helvetica", 12), fill=HINT_COLOR, tags="game_over"
    )


def update_title(window, score):
    # The score is shown in the window title
    window.title(f"Slink — Score: {score}")


def draw_game(window, canvas, game):
    # Draw everything that changes while the game is played.
    # The order matters: things drawn later are on top.
    update_title(window, game["score"])
    draw_walls(canvas, game["border"])
    draw_warning(canvas, game)   # under the apple and the snake
    draw_apple(canvas, game["apple"])
    draw_snake(canvas, game["snake"], game["direction"])
    draw_game_over(canvas, game)


def game_tick(window, canvas, game):
    # One tick: take one step, then draw it right away, so the screen
    # always shows the newest move (this makes turns feel quicker).
    # It never stops, so pressing R can start a new game at any time.
    step_game(game)   # does nothing if the game is over
    draw_game(window, canvas, game)
    delay = speed_for_score(game["score"])   # faster with a higher score
    window.after(delay, game_tick, window, canvas, game)


def create_window():
    # Make the window and the canvas (the area we draw on)
    window = tk.Tk()
    window.resizable(False, False)   # the player can't resize the window

    canvas = tk.Canvas(
        window,
        width=BOARD_WIDTH,
        height=BOARD_HEIGHT,
        bg=BOARD_COLOR,
        highlightthickness=0         # no extra border around the canvas
    )
    canvas.pack()
    return window, canvas


def main():
    window, canvas = create_window()
    game = create_game()

    draw_board(canvas)
    draw_game(window, canvas, game)

    # Send every key press to on_key_press
    window.bind("<Key>", lambda event: on_key_press(event, game))

    window.after(START_SPEED_MS, game_tick, window, canvas, game)
    window.mainloop()   # keeps the window open until the player closes it


# Only start the game when we run this file directly (not when testing)
if __name__ == "__main__":
    main()
