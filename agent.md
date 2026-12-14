# APEX DROP — agent.md

Context file for AI agents working on the APEX DROP — Python Edition project.

## Project
- Top-down Battle Royale game built with Python + Pygame (pygame-ce on Python 3.14).
- Inspired by PUBG. 50 players (1 human + 49 bots), last one standing, shrinking safe zone, weapons/loot, health/armor, kill feed, minimap.
- Entry point: `main.py` → `src.game.Game` → `Game.run()`

## Repo layout
```
apex-drop-python/
├── main.py              # Entry point
├── README.md            # Quick start
├── requirements.txt     # pygame-ce>=2.5.0
├── .gitignore           # Python/build ignores
├── index.html           # JS/HTML5 reference prototype (not part of Python build)
├── SPEC.md              # Full specification (current state, bugs, acceptance criteria)
├── TASKS.md             # Task list (SDD phases)
├── agent.md             # this file
├── plan.md              # project plan / roadmap
└── src/
    ├── __init__.py      # __version__ = "0.1.0"
    ├── constants.py     # SCREEN, FPS, MAP, WEAPONS, ZONE_PHASES, colors, bot constants
    ├── entities.py      # Entity, Player, Bot, Bullet, Loot
    ├── game.py          # Game class: init, run loop, events, update, render, collisions, loot, kill feed
    ├── hud.py           # HUD: panels, crosshair, minimap, kill feed, big map
    ├── ai.py            # spawn_bots() -> 49 bots at map edges
    ├── utils.py         # rand_range, rand_int, distance, clamp, lerp
    ├── world.py         # generate_world(): buildings, trees, loot
    └── zone.py          # Zone: shrinking safe zone with phases + damage
```

## How to run
```bash
pip install -r requirements.txt   # installs pygame-ce (imports as `pygame`)
python main.py
```

## Controls (match JS reference)
| Key | Action |
|-----|--------|
| WASD | Move |
| SHIFT | Sprint |
| CTRL | Crouch |
| Mouse | Aim |
| Click | Shoot |
| R | Reload |
| E | Pickup loot |
| 1/2/3 | Switch weapon |
| M | Toggle big map |
| ESC | Quit |
| ENTER / click | Restart after game over |

## Known / fixed issues (from SDD pass)
- `main.py.py` → renamed `main.py`
- `.gitignore.txt` → renamed `.gitignore`
- `requirements.txt` → was gitignore content, now `pygame-ce>=2.5.0`
- `src/ai.py` → created (was missing; `game.py` imports `spawn_bots()` from it)
- `game.py` → muzzle-flash/impact cleanup rewritten (removed dict-mutation side-effect hack)
- `hud.py` → added missing `from .utils import distance`
- `main.py` → removed emoji (`❌`/`🎮`) from error prints (crash on Windows cp1252 console)

## Python version note
Python 3.14.6 has no prebuilt `pygame` 2.6.1 wheel for cp314/win_amd64 and source builds fail (`distutils` removed in Py3.12). `requirements.txt` uses `pygame-ce>=2.5.0` which ships a cp314 wheel and imports as `pygame`. If you move to a machine with `pygame` wheels/MSVC, you can revert to `pygame>=2.0.0`.

## Acceptance criteria (Definition of Done)
- [ ] `pip install -r requirements.txt` installs the dependency
- [ ] `python main.py` launches a window; no import errors
- [ ] Game loop completes a match (win or loss) without crashing
- [ ] Restart works after game over (ENTER / click)
- [ ] All controls from README work
- [ ] Code follows existing style (Pygame, type hints, `src/` package layout)

## Test command
```bash
python -m compileall main.py src        # syntax check
python -c "from src.ai import spawn_bots; from src.world import generate_world; from src.zone import Zone; print('imports ok')"
python main.py                          # launch game
```
