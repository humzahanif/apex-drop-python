# APEX DROP — plan.md

Project plan and roadmap for APEX DROP — Python Edition.

## Vision
A top-down Battle Royale game in Python/Pygame, inspired by PUBG, matching the gameplay of the `index.html` JS reference prototype: 50 players, shrinking safe zone, weapons/loot, health/armor, kill feed, minimap, last-one-standing.

## Current status
Build unblocked and verified. The game launches and runs without crashing. Remaining work is polish and (optional) GUI-tested gameplay verification.

## Phase 1 — Build unblocking (COMPLETED)
| Task | Description | Status |
|------|-------------|--------|
| Rename `main.py.py` → `main.py` | Entry point was misnamed vs README | Done |
| Rewrite `requirements.txt` | Was gitignore content; now `pygame-ce>=2.5.0` | Done |
| Rename `.gitignore.txt` → `.gitignore` | Wrong suffix | Done |
| Create `src/ai.py` | `spawn_bots()` was missing; `game.py` imports it | Done |
| Fix `game.py` muzzle-flash/impact cleanup | Removed dict-mutation side-effect hack | Done |
| Fix `hud.py` missing `distance` import | `NameError` on render | Done |
| Fix `main.py` emoji prints | `❌`/`🎮` crash on Windows cp1252 console | Done |

## Phase 2 — Verification (COMPLETED / PARTIAL)
| Task | Description | Status |
|------|-------------|--------|
| `pip install -r requirements.txt` | Installs `pygame-ce` | Done |
| `python main.py` launches, runs without crash | Verified 20s+ with SDL dummy driver | Done |
| All modules import & run (bots, world, zone, player) | Verified | Done |
| Full-match smoke test (win/loss, restart, controls) | Requires GUI interaction — pending | Not done |

## Phase 3 — Parity polish vs JS reference (OPTIONAL)
| Task | Description | Status |
|------|-------------|--------|
| Big map: draw "next zone" dashed circle | JS `drawBigMap` draws it; Python HUD doesn't | Not done |
| Sound effects | JS plays shoot/hit/pickup/death/reload via Web Audio; Python has none | Not done |
| Weapon indicator: filled rect vs line | Cosmetic; Python uses a line, JS uses a filled rect | Not done |

## Phase 4 — Packaging / distribution (FUTURE)
- Build `.exe` / installer (PyInstaller, etc.)
- CI workflow for Windows/macOS/Linux wheels

## Acceptance criteria (Definition of Done)
- [ ] `pip install -r requirements.txt` installs the dependency
- [ ] `python main.py` launches a window; no import errors
- [ ] Game loop completes a match (win or loss) without crashing
- [ ] Restart works after game over (ENTER / click)
- [ ] All README controls work (WASD, SHIFT, CTRL, mouse aim/click, R, E, 1/2/3, M, ESC)
- [ ] Code follows existing style (Pygame, type hints, `src/` package layout)

## Reference
- `SPEC.md` — full specification (current state, bugs, target end state)
- `TASKS.md` — SDD task list
- `agent.md` — agent context for working on this project
- `index.html` — JS/HTML5 gameplay reference
