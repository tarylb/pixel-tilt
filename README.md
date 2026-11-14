# Pixel Tilt

A tilt-maze game for a 64x32 RGB LED matrix, controlled by tilting the LED matrix panel. Roll the ball to the green goal while dodging spinning bars, spikes, and rolling off walls and slopes.

## Hardware

- [Adafruit MatrixPortal S3](https://www.adafruit.com/product/5778)
- 64x32 RGB LED Matrix Panel (HUB75), plugged directly into the board's onboard matrix connector — no separate FeatherWing/shield needed
- Potentiometer: wiper on `A4`, outer legs on `3.3V` and `GND`
- Two buttons, both wired to `GND` with internal pull-ups:
  - Left button on `A1`
  - Right button on `A2`
  - Press both together to select in menus
- Battery voltage sensing on `A3` through a 1:1 (100k/100k) voltage divider between battery+ and ground, for the approximate battery icon shown in the lower-right corner of the main menu, brightness, and reset-confirmation screens

## Repo layout

- [circuitpython/code.py](circuitpython/code.py) — the game itself: hardware setup, persistence, and the main loop (runs on the board)
- [circuitpython/menus.py](circuitpython/menus.py) — button input handling and all the menu/UI screens (main menu, level select, calibration, brightness, reset confirmation), imported by `code.py`
- [circuitpython/physics.py](circuitpython/physics.py) — the shared collision/physics engine, imported by both `code.py` and the level editor so a physics change only has to be made once
- [circuitpython/boot.py](circuitpython/boot.py) — grants the board write access to save progress on normal power-up; hold the left button while plugging in power to keep the drive writable from your computer instead
- [circuitpython/levels_data.json](circuitpython/levels_data.json) — level layouts, edited via the level editor rather than by hand
- [circuitpython/lib/](circuitpython/lib/) — CircuitPython libraries required on the board (`adafruit_display_text`, `adafruit_matrixportal` and its own dependencies)
- [tools/level_editor.py](tools/level_editor.py) — desktop pygame tool for building and playtesting levels

## Setting up the board

1. Copy `circuitpython/code.py`, `circuitpython/menus.py`, `circuitpython/physics.py`, `circuitpython/boot.py`, `circuitpython/levels_data.json`, and the contents of `circuitpython/lib/` onto `CIRCUITPY`.
2. Power up normally to play — progress is saved to `/progress.txt` on the board.
3. To edit files from your computer again, hold the **left** button while plugging in power (progress won't save during that session).
4. To play with every level unlocked without touching your saved progress or best times at all, hold the **right** button while plugging in power instead — nothing from this session is ever written to disk, so normal-mode progress is completely unaffected.

### WiFi setup (programming over WiFi)

The main menu's **WiFi Setup** option types in a network name and password one character at a time (**left** cycles the candidate character through letters, digits, space, and symbols; **right** commits it and moves to the next character; **both** finishes typing), test-connects immediately so a typo is caught right away, and on success saves the credentials to `/settings.toml` on the board.

CircuitPython only reads `settings.toml` at boot, so **reboot the board** after a successful save to actually connect and bring up [CircuitPython's Web Workflow](https://docs.circuitpython.org/en/latest/docs/workflows.html) — its built-in over-WiFi file browser/editor, at `http://<the IP shown on screen>/`, which is what lets you add levels or update code without USB. The Web Workflow's required API password (CircuitPython won't enable the Web Workflow at all without one) is set to `password`; edit `/settings.toml` over USB afterward if you want a different one.

## Level editor

Run with:

```
python tools/level_editor.py
```

Requires `pygame` and `pygame_gui`. It's a plain desktop tool (not CircuitPython) that imports `circuitpython/physics.py`, the same collision/physics engine the on-device game uses, so what you build and playtest here matches what runs on the board.

**Mode**
- `Tab` — toggle Edit / Play

**Top menu bar (both modes)**
- **File** — Save (to wherever was last opened/saved-as, no prompt); Save As... (always prompts, and that becomes the new "last" path); Open...
- **Edit** — Undo / Redo (also `Ctrl+Z` / `Ctrl+Shift+Z`), scoped to the level currently open — switching levels, loading a file, New, or Delete all clear the history. A single Wall/Goal/Spike/Eraser drag undoes as one step, not one per pixel.
- **Level** — New, Delete, Clear (wipes the current level but keeps it in the list), and a "Go to Level N" entry per level that exists
- **Play button** — toggles Play/Edit (same as `Tab`); relabels itself "Edit" while playing, and the tool panel hides during Play since it isn't relevant there

**Right-side panel (edit mode)**
- Tool buttons — Wall, Wall Line, Goal, Spike, Ball start, Spinner, Eraser, Platform. Walls are continuous line segments, not pixel cells — there's no separate ramp type, and no grid-approximation limits on how shallow a slope can be: a wall at any angle rolls the ball at that exact angle (the physics reflects/rolls off the wall's true geometric angle), smoothly at any steepness. Spikes don't block movement like a wall — touching one kills the ball and respawns it at the start, same as falling off the edge. Platforms are yellow lines that slide back and forth along their own axis — a vertical platform moves up/down, a horizontal one moves left/right, never perpendicular to its own line — and carry the ball along with them while it's resting on one, not just block it like a wall would.
- Parameter controls for whichever tool is selected — Spinner: half-length, speed, and starting-angle sliders, plus a Direction button toggling clockwise/counterclockwise. Platform: half-length, amplitude (how far it slides from its placed position), and speed sliders, plus an Orientation button toggling vertical/horizontal. Each new spinner/platform picks up whatever the panel is currently set to. Walls all share one fixed thickness.
- Hovering the maze with Ball start / Spinner / Platform selected shows a dimmed preview of what clicking there would place; with Wall Line, once you've clicked the first point, hovering shows the line that a second click would create.

**Edit mode**
- Left-drag — Wall: freehand-draws a connected line (a polyline) following the cursor, one new wall per drag; paint with Goal / Spike; with Eraser, clears whatever's directly under the cursor — a whole wall (any point along it), spinner (if it touches its bar), or platform (if it touches its rest-position line) as one object, or a single goal/spike cell
- Left-click — Wall Line: click a start point, then an end point to create a straight wall segment between them; Ball: sets start position; Spinner / Platform: adds a new one using the panel's current parameters

**Play mode**
- Mouse or arrows/`A`/`D` — tilt
- `[` / `]` — previous / next level
- `R` — restart at the start point
- `Esc` / close window — quit
