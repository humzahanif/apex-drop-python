import math
import random
import time
from typing import List, Optional, Tuple, TYPE_CHECKING
from . import constants as C
from .utils import distance, clamp, rand_range

if TYPE_CHECKING:
    from .game import Game

class Entity:
    def __init__(self, x: float, y: float):
        self.x, self.y = x, y
        self.vx, self.vy = 0.0, 0.0
        self.angle = 0.0
        self.health, self.max_health = C.PLAYER_MAX_HEALTH, C.PLAYER_MAX_HEALTH
        self.armor = 0
        self.alive = True
        self.radius = C.PLAYER_RADIUS
        self.weapons: List[str] = ["pistol"]
        self.current_weapon = 0
        self.ammo = {"pistol": 12, "ar": 0, "shotgun": 0, "sniper": 0}
        self.reload_timer = 0.0
        self.fire_cooldown = 0.0
        self.name = ""
        self.color = C.COLOR_PLAYER
        self.kills = 0
        self.hit_flash = 0.0
        self.sprinting = False
        self.crouching = False

    @property
    def weapon(self) -> str: return self.weapons[self.current_weapon]
    @property
    def weapon_data(self) -> dict: return C.WEAPONS[self.weapon]
    @property
    def speed(self) -> float:
        s = C.PLAYER_BASE_SPEED
        if self.sprinting: s *= C.PLAYER_SPRINT_MULT
        if self.crouching: s *= C.PLAYER_CROUCH_MULT
        return s

    def take_damage(self, dmg: float, attacker: Optional["Entity"] = None):
        if not self.alive: return
        actual = dmg
        if self.armor > 0: actual = dmg - min(self.armor * 25, dmg * 0.6)
        self.health -= actual
        self.hit_flash = 0.2
        if self.health <= 0:
            self.health = 0
            self.alive = False
            if attacker and attacker is not self: attacker.kills += 1

class Player(Entity):
    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.name = "YOU"
        self.color = C.COLOR_PLAYER

    def update(self, game: "Game", dt: float, keys, mouse_pos: Tuple[int, int], mouse_down: bool, camera: Tuple[float, float]):
        if not self.alive: return
        self.sprinting = keys.get("shift", False)
        self.crouching = keys.get("ctrl", False)
        dx, dy = 0.0, 0.0
        if keys.get("w", False): dy -= 1
        if keys.get("s", False): dy += 1
        if keys.get("a", False): dx -= 1
        if keys.get("d", False): dx += 1
        length = math.hypot(dx, dy)
        if length > 0: dx, dy = dx/length, dy/length
        self.vx, self.vy = dx * self.speed, dy * self.speed
        
        world_mouse_x = mouse_pos[0] + camera[0] - C.SCREEN_WIDTH / 2
        world_mouse_y = mouse_pos[1] + camera[1] - C.SCREEN_HEIGHT / 2
        self.angle = math.atan2(world_mouse_y - self.y, world_mouse_x - self.x)
        
        if mouse_down: self.try_shoot(game)
        if self.reload_timer > 0:
            self.reload_timer -= dt
            if self.reload_timer <= 0: self.ammo[self.weapon] = self.weapon_data["magazine"]
        if self.fire_cooldown > 0: self.fire_cooldown -= dt
        if self.hit_flash > 0: self.hit_flash -= dt
        self.move_and_collide(game, dt)

    def try_shoot(self, game: "Game"):
        if self.reload_timer > 0 or self.fire_cooldown > 0 or self.ammo[self.weapon] <= 0: return
        self.fire(game)

    def fire(self, game: "Game"):
        w = self.weapon_data
        self.ammo[self.weapon] -= 1
        self.fire_cooldown = w["fire_rate"]
        for _ in range(w["pellets"]):
            spread = (random.random() - 0.5) * w["spread"] * 2
            a = self.angle + spread
            game.bullets.append(Bullet(self.x + math.cos(self.angle)*20, self.y + math.sin(self.angle)*20, math.cos(a)*w["bullet_speed"], math.sin(a)*w["bullet_speed"], w["damage"], w["range"], self))
        game.muzzle_flashes.append({"x": self.x + math.cos(self.angle)*22, "y": self.y + math.sin(self.angle)*22, "life": 0.06, "angle": self.angle})

    def move_and_collide(self, game: "Game", dt: float):
        nx, ny = self.x + self.vx * dt, self.y + self.vy * dt
        if not game.collides_with_buildings(nx, self.y, self.radius): self.x = nx
        if not game.collides_with_buildings(self.x, ny, self.radius): self.y = ny
        self.x = clamp(self.x, self.radius, C.MAP_SIZE - self.radius)
        self.y = clamp(self.y, self.radius, C.MAP_SIZE - self.radius)

class Bot(Entity):
    def __init__(self, x: float, y: float, bot_id: int):
        super().__init__(x, y)
        self.id = bot_id
        self.name = f"BOT_{bot_id}"
        import colorsys
        r, g, b = colorsys.hsv_to_rgb((bot_id * 47) % 360 / 360.0, 0.55, 0.55)
        self.color = (int(r*255), int(g*255), int(b*255))
        self.state = "wander"
        self.target = None
        self.wander_target = self._pick_wander_target()
        self.state_timer = 0.0
        self.skill = rand_range(C.BOT_MIN_SKILL, C.BOT_MAX_SKILL)
        self.reaction_delay = rand_range(0.3, 0.9)
        self.saw_enemy_timer = 0.0

    def _pick_wander_target(self): return (rand_range(100, C.MAP_SIZE-100), rand_range(100, C.MAP_SIZE-100))

    def update(self, game: "Game", dt: float):
        if not self.alive: return
        if self.reload_timer > 0:
            self.reload_timer -= dt
            if self.reload_timer <= 0: self.ammo[self.weapon] = self.weapon_data["magazine"]
        if self.fire_cooldown > 0: self.fire_cooldown -= dt
        if self.hit_flash > 0: self.hit_flash -= dt
        self.think(game, dt)
        self.act(game, dt)
        self.move_and_collide(game, dt)

    def think(self, game: "Game", dt: float):
        self.state_timer -= dt
        zone_dist = distance((self.x, self.y), (game.zone.current_x, game.zone.current_y))
        if zone_dist > game.zone.current_radius - 50:
            self.state = "flee_zone"; return
        if self.health < 40:
            medkit = game.find_nearest_loot(self.x, self.y, "medkit")
            if medkit and distance((self.x, self.y), (medkit.x, medkit.y)) < C.BOT_LOOT_RANGE:
                self.state, self.target = "seek_loot", medkit; return
        if self.ammo[self.weapon] <= 2:
            loot = game.find_nearest_loot(self.x, self.y)
            if loot and distance((self.x, self.y), (loot.x, loot.y)) < C.BOT_LOOT_RANGE:
                self.state, self.target = "seek_loot", loot; return
        
        enemy = self._find_visible_enemy(game)
        if enemy:
            self.saw_enemy_timer, self.state, self.target = 3.0, "engage", enemy; return
        if self.saw_enemy_timer > 0:
            self.saw_enemy_timer -= dt; self.state = "engage"; return
        
        self.state = "wander"
        if distance((self.x, self.y), self.wander_target) < 50 or self.state_timer <= 0:
            self.wander_target = self._pick_wander_target()
            self.state_timer = rand_range(5, 12)

    def _find_visible_enemy(self, game: "Game"):
        best, best_d = None, C.BOT_VISION_RANGE
        for e in [game.player] + game.bots:
            if e is self or not e.alive: continue
            d = distance((self.x, self.y), (e.x, e.y))
            if d < best_d and game.has_line_of_sight(self.x, self.y, e.x, e.y): best, best_d = e, d
        return best

    def act(self, game: "Game", dt: float):
        if self.state == "flee_zone":
            a = math.atan2(game.zone.current_y - self.y, game.zone.current_x - self.x)
            self.vx, self.vy, self.angle, self.sprinting = math.cos(a)*self.speed*1.4, math.sin(a)*self.speed*1.4, a, True
        elif self.state == "seek_loot" and self.target and self.target.alive:
            if distance((self.x, self.y), (self.target.x, self.target.y)) < C.BOT_PICKUP_RANGE: game.try_pickup_by(self, self.target)
            a = math.atan2(self.target.y - self.y, self.target.x - self.x)
            self.vx, self.vy, self.angle = math.cos(a)*self.speed, math.sin(a)*self.speed, a
        elif self.state == "engage" and self.target and self.target.alive:
            d = distance((self.x, self.y), (self.target.x, self.target.y))
            w = self.weapon_data
            aim_angle = math.atan2(self.target.y - self.y, self.target.x - self.x)
            self.angle = aim_angle + (1 - self.skill) * 0.3 * (random.random() - 0.5)
            strafe = math.sin(time.time() * 3 + self.id) * 0.8
            perp = aim_angle + math.pi / 2
            self.vx, self.vy = math.cos(perp)*self.speed*strafe, math.sin(perp)*self.speed*strafe
            optimal = w["range"] * 0.5
            if d > optimal + 50: self.vx += math.cos(aim_angle)*self.speed*0.6; self.vy += math.sin(aim_angle)*self.speed*0.6
            elif d < optimal - 100: self.vx -= math.cos(aim_angle)*self.speed*0.5; self.vy -= math.sin(aim_angle)*self.speed*0.5
            
            if d < w["range"] and game.has_line_of_sight(self.x, self.y, self.target.x, self.target.y):
                self.reaction_delay -= dt
                if self.reaction_delay <= 0 and self.fire_cooldown <= 0 and self.ammo[self.weapon] > 0 and self.reload_timer <= 0:
                    self.fire(game)
                    self.reaction_delay = rand_range(0.15, 0.5) * (1.2 - self.skill)
            if self.ammo[self.weapon] <= 0 and self.reload_timer <= 0: self.reload_timer = w["reload_time"]
        else:
            a = math.atan2(self.wander_target[1] - self.y, self.wander_target[0] - self.x)
            self.vx, self.vy, self.angle = math.cos(a)*self.speed, math.sin(a)*self.speed, a

    def fire(self, game: "Game"):
        w = self.weapon_data
        self.ammo[self.weapon] -= 1
        self.fire_cooldown = w["fire_rate"]
        for _ in range(w["pellets"]):
            spread = (random.random() - 0.5) * w["spread"] * 2
            a = self.angle + spread
            game.bullets.append(Bullet(self.x + math.cos(self.angle)*20, self.y + math.sin(self.angle)*22, math.cos(a)*w["bullet_speed"], math.sin(a)*w["bullet_speed"], w["damage"], w["range"], self))
        game.muzzle_flashes.append({"x": self.x + math.cos(self.angle)*22, "y": self.y + math.sin(self.angle)*22, "life": 0.06, "angle": self.angle})

    def move_and_collide(self, game: "Game", dt: float):
        nx, ny = self.x + self.vx * dt, self.y + self.vy * dt
        if not game.collides_with_buildings(nx, self.y, self.radius): self.x = nx
        else: self.wander_target = self._pick_wander_target()
        if not game.collides_with_buildings(self.x, ny, self.radius): self.y = ny
        else: self.wander_target = self._pick_wander_target()
        self.x = clamp(self.x, self.radius, C.MAP_SIZE - self.radius)
        self.y = clamp(self.y, self.radius, C.MAP_SIZE - self.radius)

class Bullet:
    def __init__(self, x: float, y: float, vx: float, vy: float, damage: float, max_range: float, owner: Entity):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.damage, self.max_range, self.traveled = damage, max_range, 0.0
        self.owner, self.alive = owner, True

    def update(self, game: "Game", dt: float):
        dx, dy = self.vx * 60 * dt, self.vy * 60 * dt
        self.x += dx; self.y += dy; self.traveled += math.hypot(dx, dy)
        if self.traveled > self.max_range or self.x < 0 or self.x > C.MAP_SIZE or self.y < 0 or self.y > C.MAP_SIZE:
            self.alive = False; return
        for b in game.buildings:
            if b["x"] < self.x < b["x"] + b["w"] and b["y"] < self.y < b["y"] + b["h"]:
                self.alive = False
                game.impacts.append({"x": self.x, "y": self.y, "life": 0.3, "blood": False})
                return
        for e in [game.player] + game.bots:
            if e is self.owner or not e.alive: continue
            if distance((self.x, self.y), (e.x, e.y)) < e.radius:
                e.take_damage(self.damage, self.owner)
                self.alive = False
                game.impacts.append({"x": self.x, "y": self.y, "life": 0.3, "blood": True})
                game.add_kill_feed(self.owner, e)
                return

class Loot:
    def __init__(self, x: float, y: float, loot_type: str):
        self.x, self.y, self.type, self.alive = x, y, loot_type, True
        self.bob = random.random() * math.pi * 2