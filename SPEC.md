# APEX DROP — Python Edition — Specification

## 1. Project Overview
A top-down Battle Royale game built with Python and Pygame, inspired by PUBG. 50 players (1 human + 49 bots), last one standing, shrinking safe zone, weapons/loot, health/armor, kill feed, minimap.

**Entry point:** `main.py` → `src.game.Game` → `Game.run()`

**Reference:** `index.html` (JS/HTML5 prototype with identical gameplay, weapons, zone phases, HUD, kill feed, minimap, big map).

## 2. Current State (as found)

### 2.1 Files present
| File | Notes |
|------|-------|
| `main.py.py` | Entry point. Imports `from src.game import Game`. Double `.py.py` extension is wrong — should be `main.py`. |
| `src/__init__.py` | Package marker, `__version__ = "0.1.0"`. |
| `src/constants.py` | Screen, FPS, map size, player stats, WEAPONS dict, ZONE_PHASES, colors, bot constants. |
| `src/entities.py` | `Entity`, `Player`, `Bot`, `Bullet`, `Loot` classes. |
| `src/game.py` | `Game` class: init, run loop, event handling, update, render, collisions, line-of-sight, loot pickup, kill feed. |
| `src/hud.py` | `HUD` class: bottom panel, top panel, crosshair, minimap, kill feed, pickup notification, big map. |
| `src/utils.py` | `rand_range`, `rand_int`, `distance`, `clamp`, `lerp`. |
| `src/world.py` | `generate_world()`: buildings, trees, loot generation matching the JS prototype. |
| `src/zone.py` | `Zone` class: shrinking safe zone with phases, damage outside zone. |
| `index.html` | JS reference implementation (not part of Python build). |
| `README.md` | Quick start: `pip install -r requirements.txt` then `python main.py`. |
| `requirements.txt` | **BUG:** Contains `.gitignore` patterns (`__pycache__/`, `venv/`, …) instead of `pygame`. |
| `.gitignore.txt` | Should be named `.gitignore` (no `.txt` suffix). |

### 2.2 Known bugs / missing pieces (blocking run)

1. **Missing `src/ai.py`** — `game.py` line 10 imports `from .ai import spawn_bots`, but `src/ai.py` does not exist. `Game._start_new_game()` calls `spawn_bots()`. The game cannot start without it.

2. **`requirements.txt` has wrong content** — It lists gitignore patterns, not `pygame`. `pip install -r requirements.txt` installs nothing useful; the game lacks its only dependency.

3. **`main.py.py` misnamed** — README says `python main.py`, but the file is `main.py.py`. `python main.py` fails with "No such file".

4. **`.gitignore.txt` misnamed** — Should be `.gitignore` so Git ignores build artifacts.

5. **`game.py` line 96 hacky/incorrect muzzle-flash filtering:**
   ```python
   self.muzzle_flashes = [m for m in self.muzzle_flashes if (m.update({"life": m["life"] - dt}) or m["life"] - dt) > 0]
   ```
   Mutates dicts during a filter via `m.update(...)` side effect. Works by accident but is unclear and fragile. Should decrement `life` cleanly then filter.

6. **No sound** — The JS reference plays shoot/hit/pickup/death/reload sounds via Web Audio API. The Python port has no audio at all. (Enhancement, not a blocker.)

### 2.3 Deviations from JS reference (intentional or incidental)
- Python `Player.fire()` / `Bot.fire()` do **not** play sound (JS does).
- Python `HUD._draw_big_map` does **not** draw the "next zone" dashed circle (JS `drawBigMap` does).
- Python `_draw_entities` weapon indicator is a line; JS draws a filled rect. Cosmetic only.
- Python kill feed renders attacker `▶` victim; JS same. Consistent.

## 3. Target End State
The game must:
1. Launch with `pip install -r requirements.txt && python main.py`.
2. Open a 1280×720 Pygame window titled "APEX DROP - Battle Royale".
3. Spawn 1 player + 49 bots across the 3200×3200 map with buildings, trees, and loot.
4. Support movement (WASD), sprint (SHIFT), crouch (CTRL), aim (mouse), shoot (click), reload (R), pickup (E), switch weapons (1/2/3), toggle big map (M).
5. Run the shrink-zone battle royale loop: bots AI (wander/seek loot/flee zone/engage), bullets collide with buildings/entities, zone damage outside safe radius, kill feed, placement tracking.
6. End game when player dies (ELIMINATED) or all bots dead (WINNER WINNER); allow restart (ENTER or click).
7. Render HUD (HP, armor, weapon, ammo, placement, kills, zone timer), minimap, kill feed, pickup notifications.
8. Be importable as a package (`from src.game import Game`).

## 4. Acceptance Criteria (Definition of Done)
- [ ] `python main.py` runs and opens a window; no import errors.
- [ ] `pip install -r requirements.txt` installs `pygame`.
- [ ] `.gitignore` present and correctly named.
- [ ] `src/ai.py` exists with `spawn_bots()` returning 49 `Bot` instances.
- [ ] Game loop completes a match (win or loss) without crashing.
- [ ] Restart works after game over.
- [ ] All keyboard/mouse controls from README work.
- [ ] Code follows existing style (Pygame, type hints, `src/` package layout).

## 5. Implementation Plan (SDD Tasks)
See `TASKS.md`.

## 6. Non-Goals (out of scope for this pass)
- Web Audio / sound effects (can be added later; `playsound`/`pygame.mixer` optional).
- Packaging to `.exe` / installer.
- Multiplayer / networking.
