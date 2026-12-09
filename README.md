# Slink

Slink is a Snake game in Python where the walls close in on you while you play. I made it for CSC 124 at American University. It uses only tkinter, so there is nothing extra to install.

## How to play

Use the arrow keys to move the snake and eat the red apples. Each apple gives you 1 point and makes the snake longer. Your score shows in the window title.

You lose if you hit a wall or hit your own body. Press R any time to start over.

The twist is the shrinking arena. Every 4 apples the walls close in by 1 cell on all four sides. Before it happens, the cells that are about to become wall flash light red. If part of your snake is still in the red cells when the walls try to close, the walls wait until you are all the way out, so you never die for something you could not fix.

The arena stops at 10 by 10 so the game never runs out of space. After that the game gets harder by getting faster. The snake speeds up a little every 2 apples, up to a top speed.

## How to run it

1. Install Python 3 from python.org if you don't have it. It comes with tkinter.
2. Download this repo. Click the green Code button and choose Download ZIP, then unzip it.
3. Open a terminal in the unzipped folder and run:

```
python3 slink.py
```

On Windows use `python slink.py`. On some Linux systems you may need to install tkinter first with `sudo apt install python3-tk`.

Click the game window once so it gets your key presses.

## Tests

There are 95 tests for the game rules. They don't open a window, so they run in under a second:

```
python3 -m unittest test_slink
```

## Settings

All the numbers you might want to change are constants at the top of `slink.py`. For example `APPLES_PER_SHRINK` is how many apples before the walls close, `MIN_ARENA_SIZE` is the smallest the arena gets, and `START_SPEED_MS` and `FASTEST_SPEED_MS` control how fast the snake moves.

## How the code is organized

The code has three parts. The settings are at the top. The game rules are functions that only change one dictionary called `game`, like `step_game` and `shrink_if_ready`. The drawing functions only read that dictionary and draw it, like `draw_game` and `draw_snake`. Keeping rules and drawing apart is what makes the tests possible.

## Files

- `slink.py` the game
- `test_slink.py` the tests
- `claude_code_chat.txt` export of the Claude Code session I used to build it

## How I built it

I built Slink step by step. I wrote the prompts and tested every step by playing it, and Claude Code wrote the code. After playing I found problems myself, like the walls closing too fast, apples spawning where the wall was about to be, and fast key presses getting lost, and I asked for fixes. The snake and apple drawings were also improved at the end.

Julio Leon Kayser
