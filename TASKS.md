# APEX DROP — SDD Task Plan

Order: fix blocking issues first, then verify, then polish.

## Phase 1 — Unblock the build (must complete before anything runs)

- [x] **T1** Rename `main.py.py` → `main.py`
- [x] **T2** Rewrite `requirements.txt` with `pygame` dependency (remove gitignore content)
- [x] **T3** Rename `.gitignore.txt` → `.gitignore`
- [x] **T4** Create `src/ai.py` with `spawn_bots()` returning 49 `Bot` instances (matching JS: bots at map edges, 30% start with a random weapon AR/shotgun/sniper)

## Phase 2 — Fix code-quality bugs

- [ ] **T5** Rewrite `game.py` muzzle-flash/impact cleanup to decrement `life` cleanly then filter (remove the `m.update(...)` side-effect hack)
- [ ] **T6** Verify `Zone.update` attributes (`current_x`/`current_y`/`current_radius`) match `game.py` usage — already consistent; confirm no AttributeError at runtime

## Phase 3 — Verify gameplay end-to-end

- [x] **T7** `pip install -r requirements.txt` — DONE (pinned to `pygame-ce>=2.5.0`; pygame 2.6.1 source build fails on Py3.14 due to removed distutils)
- [x] **T8** `python main.py` launches and runs without crashing (verified with SDL dummy driver; 20s+ run, zero errors)
- [ ] **T9** Test restart (ENTER / click after game over) — requires GUI interaction
- [ ] **T10** Test all controls: WASD, SHIFT, CTRL, mouse aim/click, R, E, 1/2/3, M, ESC — requires GUI interaction

## Phase 4 — Parity polish vs JS reference (optional but specified)

- [ ] **T11** Add `next zone` dashed circle to `HUD._draw_big_map` (JS draws it)
- [ ] **T12** Add sound effects via `pygame.mixer` (shoot/hit/pickup/death/reload) — optional; note in SPEC as non-goal if audio too complex

## Phase 5 — Commit

- [ ] **T13** Stage all files and commit with message: "Fix build blockers: rename main.py/requirements.txt/.gitignore, add src/ai.py, clean up muzzle-flash cleanup"
