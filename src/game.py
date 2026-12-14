import math
import random
import time
from typing import Dict, List, Optional, Tuple
import pygame
from . import constants as C
from .entities import Player, Bot, Bullet, Loot
from .world import generate_world
from .zone import Zone
from .ai import spawn_bots
from .hud import HUD
from .utils import distance

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((C.SCREEN_WIDTH, C.SCREEN_HEIGHT))
        pygame.display.set_caption(C.TITLE)
        self.clock = pygame.time.Clock()
        self.hud = HUD(self.screen)
        self.running, self.game_over, self.won = True, False, False
        self.show_big_map, self.start_time = False, 0.0
        self.player: Optional[Player] = None
        self.bots: List[Bot] = []
        self.bullets: List[Bullet] = []
        self.loot: List[Loot] = []
        self.buildings: List[Dict] = []
        self.trees: List[Dict] = []
        self.zone: Optional[Zone] = None
        self.muzzle_flashes: List[Dict] = []
        self.impacts: List[Dict] = []
        self.kill_feed: List[Dict] = []
        self.pickup_notif: Optional[Dict] = None
        self.placement = C.BOT_COUNT + 1
        self.camera = (0.0, 0.0)
        self.mouse_pos = (0, 0)
        self.mouse_down = False
        self.keys: Dict[str, bool] = {}
        self._start_new_game()

    def _start_new_game(self):
        self.buildings, self.trees, self.loot = generate_world()
        self.player = Player(C.MAP_SIZE/2 + random.uniform(-200, 200), C.MAP_SIZE/2 + random.uniform(-200, 200))
        self.bots = spawn_bots()
        self.bullets, self.muzzle_flashes, self.impacts, self.kill_feed = [], [], [], []
        self.zone = Zone()
        self.pickup_notif = None
        self.placement = C.BOT_COUNT + 1
        self.game_over, self.won = False, False
        self.start_time = time.time()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(C.FPS) / 1000.0, 0.05)
            self._handle_events()
            if not self.game_over: self._update(dt)
            self._render()
        pygame.quit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: self.running = False
                elif event.key == pygame.K_m: self.show_big_map = not self.show_big_map
                elif event.key == pygame.K_r: self._try_reload()
                elif event.key == pygame.K_e: self._try_pickup()
                elif event.key == pygame.K_1: self._switch_weapon(0)
                elif event.key == pygame.K_2: self._switch_weapon(1)
                elif event.key == pygame.K_3: self._switch_weapon(2)
                elif event.key == pygame.K_RETURN and self.game_over: self._start_new_game()
                key_name = pygame.key.name(event.key).lower()
                if "shift" in key_name: key_name = "shift"
                elif "ctrl" in key_name: key_name = "ctrl"
                self.keys[key_name] = True
            elif event.type == pygame.KEYUP:
                key_name = pygame.key.name(event.key).lower()
                if "shift" in key_name: key_name = "shift"
                elif "ctrl" in key_name: key_name = "ctrl"
                self.keys[key_name] = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.mouse_down = True
                    if self.game_over: self._start_new_game()
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1: self.mouse_down = False
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos

    def _update(self, dt: float):
        self.player.update(self, dt, self.keys, self.mouse_pos, self.mouse_down, self.camera)
        for bot in self.bots: bot.update(self, dt)
        for bullet in self.bullets: bullet.update(self, dt)
        self.bullets = [b for b in self.bullets if b.alive]
        self.zone.update(dt, [self.player] + self.bots, self.add_kill_feed)
        self.muzzle_flashes = [m for m in self.muzzle_flashes if (m.update({"life": m["life"] - dt}) or m["life"] - dt) > 0]
        self.muzzle_flashes = [m for m in self.muzzle_flashes if m["life"] > 0]
        self.impacts = [i for i in self.impacts if (i.__setitem__("life", i["life"] - dt) or i["life"]) > 0]
        self.impacts = [i for i in self.impacts if i["life"] > 0]
        for k in self.kill_feed: k["time"] -= dt
        self.kill_feed = [k for k in self.kill_feed if k["time"] > 0][:6]
        if self.pickup_notif:
            self.pickup_notif["time"] -= dt
            if self.pickup_notif["time"] <= 0: self.pickup_notif = None
        
        self.camera = (self.camera[0] + (self.player.x - self.camera[0]) * 0.15, self.camera[1] + (self.player.y - self.camera[1]) * 0.15)
        if not self.player.alive: self.game_over = True; self.won = False; return
        alive_bots = sum(1 for b in self.bots if b.alive)
        self.placement = alive_bots + 1
        if alive_bots == 0: self.game_over = True; self.won = True

    def _render(self):
        self.screen.fill(C.COLOR_BG)
        ox, oy = C.SCREEN_WIDTH / 2 - self.camera[0], C.SCREEN_HEIGHT / 2 - self.camera[1]
        self._draw_ground(ox, oy)
        self._draw_zone_floor(ox, oy)
        self._draw_buildings(ox, oy)
        self._draw_loot(ox, oy)
        self._draw_entities(ox, oy)
        self._draw_bullets(ox, oy)
        self._draw_muzzle_flashes(ox, oy)
        self._draw_impacts(ox, oy)
        self._draw_zone_wall(ox, oy)
        self.hud.draw(self)
        if self.game_over: self._draw_game_over()
        pygame.display.flip()

    def _draw_ground(self, ox: float, oy: float):
        step = C.TILE_SIZE
        start_x = int((self.camera[0] - C.SCREEN_WIDTH / 2) / step) * step
        start_y = int((self.camera[1] - C.SCREEN_HEIGHT / 2) / step) * step
        for x in range(start_x, int(self.camera[0] + C.SCREEN_WIDTH / 2) + step, step):
            if 0 <= x <= C.MAP_SIZE: pygame.draw.line(self.screen, (40, 50, 40), (int(x + ox), 0), (int(x + ox), C.SCREEN_HEIGHT))
        for y in range(start_y, int(self.camera[1] + C.SCREEN_HEIGHT / 2) + step, step):
            if 0 <= y <= C.MAP_SIZE: pygame.draw.line(self.screen, (40, 50, 40), (0, int(y + oy)), (C.SCREEN_WIDTH, int(y + oy)))
        pygame.draw.rect(self.screen, (85, 85, 85), (int(ox), int(oy), C.MAP_SIZE, C.MAP_SIZE), 4)

    def _draw_zone_floor(self, ox: float, oy: float):
        mask = pygame.Surface((C.SCREEN_WIDTH, C.SCREEN_HEIGHT), pygame.SRCALPHA)
        mask.fill((40, 100, 220, 40))
        pygame.draw.circle(mask, (0, 0, 0, 0), (int(self.zone.current_x + ox), int(self.zone.current_y + oy)), int(self.zone.current_radius))
        self.screen.blit(mask, (0, 0))

    def _draw_zone_wall(self, ox: float, oy: float):
        pygame.draw.circle(self.screen, C.COLOR_ZONE, (int(self.zone.current_x + ox), int(self.zone.current_y + oy)), int(self.zone.current_radius), 3)

    def _draw_buildings(self, ox: float, oy: float):
        for b in self.buildings:
            x, y = int(b["x"] + ox), int(b["y"] + oy)
            pygame.draw.rect(self.screen, C.COLOR_BUILDING, (x, y, int(b["w"]), int(b["h"])))
            pygame.draw.rect(self.screen, C.COLOR_BUILDING_BORDER, (x, y, int(b["w"]), int(b["h"])), 2)
        for t in self.trees:
            x, y, r = int(t["x"] + ox), int(t["y"] + oy), int(t["r"])
            pygame.draw.circle(self.screen, C.COLOR_TREE_DARK, (x, y), r)
            pygame.draw.circle(self.screen, C.COLOR_TREE_LIGHT, (x - r//3, y - r//3), r*2//3)

    def _draw_loot(self, ox: float, oy: float):
        t = time.time()
        for l in self.loot:
            if not l.alive: continue
            bob = math.sin(t * 3 + l.bob) * 2
            x, y = int(l.x + ox), int(l.y + oy + bob)
            pygame.draw.rect(self.screen, C.LOOT_COLORS.get(l.type, C.COLOR_WHITE), (x - 8, y - 8, 16, 16))
            pygame.draw.rect(self.screen, C.COLOR_BLACK, (x - 8, y - 8, 16, 16), 1)

    def _draw_entities(self, ox: float, oy: float):
        all_entities = sorted(self.bots + [self.player], key=lambda e: e.y)
        for e in all_entities:
            x, y = int(e.x + ox), int(e.y + oy)
            if not e.alive:
                pygame.draw.circle(self.screen, (80, 20, 20), (x, y), int(e.radius * 0.9))
                continue
            pygame.draw.ellipse(self.screen, (0, 0, 0, 80), (x - int(e.radius*0.9), y + int(e.radius*0.4), int(e.radius*1.8), int(e.radius*0.8)))
            color = C.COLOR_WHITE if e.hit_flash > 0 else e.color
            pygame.draw.circle(self.screen, color, (x, y), int(e.radius))
            pygame.draw.circle(self.screen, C.COLOR_BLACK, (x, y), int(e.radius), 2)
            w_color = e.weapon_data["color"]
            pygame.draw.line(self.screen, w_color, (x, y), (x + int(math.cos(e.angle)*20), y + int(math.sin(e.angle)*20)), 4)
            d = distance((e.x, e.y), (self.player.x, self.player.y))
            if e is self.player or d < 300:
                bw, bx, by = 34, x - 17, y - int(e.radius) - 12
                pygame.draw.rect(self.screen, (0, 0, 0), (bx, by, bw, 4))
                hp_color = C.COLOR_HEALTH_HIGH if e.health > 50 else C.COLOR_HEALTH_MED if e.health > 25 else C.COLOR_HEALTH_LOW
                pygame.draw.rect(self.screen, hp_color, (bx, by, int(bw * e.health / e.max_health), 4))

    def _draw_bullets(self, ox: float, oy: float):
        for b in self.bullets:
            pygame.draw.line(self.screen, C.COLOR_BULLET, (int(b.x + ox), int(b.y + oy)), (int(b.x - b.vx*0.8 + ox), int(b.y - b.vy*0.8 + oy)), 2)

    def _draw_muzzle_flashes(self, ox: float, oy: float):
        for m in self.muzzle_flashes:
            alpha = max(0, min(255, int(m["life"] * 15 * 255)))
            s = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 220, 80, alpha), (10, 10), 8)
            self.screen.blit(s, (int(m["x"] + ox) - 10, int(m["y"] + oy) - 10))

    def _draw_impacts(self, ox: float, oy: float):
        for i in self.impacts:
            alpha = max(0, min(255, int(i["life"] * 3 * 255)))
            color = (180, 30, 30, alpha) if i["blood"] else (200, 200, 200, alpha)
            s = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(s, color, (4, 4), 4)
            self.screen.blit(s, (int(i["x"] + ox) - 4, int(i["y"] + oy) - 4))

    def _draw_game_over(self):
        overlay = pygame.Surface((C.SCREEN_WIDTH, C.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 5, 10, 230))
        self.screen.blit(overlay, (0, 0))
        title, color = ("WINNER WINNER", C.COLOR_GOLD) if self.won else ("ELIMINATED", (204, 51, 51))
        font_title = pygame.font.SysFont("courier", 64, bold=True)
        title_surf = font_title.render(title, True, color)
        self.screen.blit(title_surf, (C.SCREEN_WIDTH // 2 - title_surf.get_width() // 2, C.SCREEN_HEIGHT // 2 - 80))
        font = pygame.font.SysFont("courier", 20)
        elapsed = int(time.time() - self.start_time)
        mm, ss = divmod(elapsed, 60)
        texts = [(f"Kills: {self.player.kills} · Placement: #{self.placement}", -20, C.COLOR_WHITE), (f"Time survived: {mm}:{ss:02d}", 10, C.COLOR_WHITE), ("Press ENTER or CLICK to play again", 60, C.COLOR_GOLD)]
        for text, y_off, c in texts:
            surf = font.render(text, True, c)
            self.screen.blit(surf, (C.SCREEN_WIDTH // 2 - surf.get_width() // 2, C.SCREEN_HEIGHT // 2 + y_off))

    def collides_with_buildings(self, x: float, y: float, r: float) -> bool:
        for b in self.buildings:
            cx, cy = max(b["x"], min(x, b["x"] + b["w"])), max(b["y"], min(y, b["y"] + b["h"]))
            if math.hypot(x - cx, y - cy) < r: return True
        for t in self.trees:
            if math.hypot(x - t["x"], y - t["y"]) < r + t["r"] * 0.4: return True
        return False

    def has_line_of_sight(self, x1: float, y1: float, x2: float, y2: float) -> bool:
        d = math.hypot(x2 - x1, y2 - y1)
        for i in range(1, max(1, int(d / 30))):
            t = i / max(1, int(d / 30))
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            for b in self.buildings:
                if b["x"] < x < b["x"] + b["w"] and b["y"] < y < b["y"] + b["h"]: return False
        return True

    def find_nearest_loot(self, x: float, y: float, filter_type: Optional[str] = None) -> Optional[Loot]:
        best, best_d = None, C.BOT_LOOT_RANGE
        for l in self.loot:
            if not l.alive or (filter_type and l.type != filter_type): continue
            d = distance((x, y), (l.x, l.y))
            if d < best_d: best, best_d = l, d
        return best

    def add_kill_feed(self, attacker: Optional[object], victim: object, zone_kill: bool = False):
        self.kill_feed.insert(0, {"attacker": attacker.name if attacker else None, "victim": victim.name, "zone": zone_kill, "time": 5.0})

    def _try_reload(self):
        if not self.player or not self.player.alive or self.player.reload_timer > 0: return
        if self.player.ammo[self.player.weapon] >= self.player.weapon_data["magazine"]: return
        self.player.reload_timer = self.player.weapon_data["reload_time"]

    def _try_pickup(self):
        if not self.player or not self.player.alive: return
        best, best_d = None, 40
        for l in self.loot:
            if not l.alive: continue
            d = distance((self.player.x, self.player.y), (l.x, l.y))
            if d < best_d: best, best_d = l, d
        if best: self._pickup_loot(self.player, best)

    def try_pickup_by(self, entity, loot: Loot):
        self._pickup_loot(entity, loot)

    def _pickup_loot(self, entity, loot: Loot):
        t = loot.type
        picked = False
        if t in ("ar", "shotgun", "sniper"):
            if t not in entity.weapons:
                if len(entity.weapons) < 3: entity.weapons.append(t)
                else: entity.weapons[entity.current_weapon] = t
                entity.ammo[t] = C.WEAPONS[t]["magazine"]
                picked = True
            else:
                entity.ammo[t] = min(C.WEAPONS[t]["magazine"] * 3, entity.ammo[t] + C.WEAPONS[t]["magazine"])
                picked = True
        elif t == "ammo":
            for w in entity.weapons: entity.ammo[w] = min(C.WEAPONS[w]["magazine"] * 4, entity.ammo[w] + 30)
            picked = True
        elif t == "medkit":
            if entity.health < entity.max_health: entity.health = min(entity.max_health, entity.health + 60); picked = True
        elif t in ("armor1", "armor2", "armor3"):
            if int(t[-1]) > entity.armor: entity.armor = int(t[-1]); picked = True
        if picked:
            loot.alive = False
            if entity is self.player: self.pickup_notif = {"text": t.upper(), "time": 1.5}

    def _switch_weapon(self, idx: int):
        if self.player and idx < len(self.player.weapons):
            self.player.current_weapon = idx
            self.player.reload_timer = 0