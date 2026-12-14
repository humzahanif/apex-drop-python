from typing import List, TYPE_CHECKING
from . import constants as C
from .utils import clamp, lerp, distance, rand_range

if TYPE_CHECKING:
    from .entities import Entity

class Zone:
    def __init__(self):
        self.phase = 0
        self.current_x, self.current_y = C.MAP_SIZE / 2, C.MAP_SIZE / 2
        self.current_radius = C.MAP_SIZE * 0.7
        self.next_x = C.MAP_SIZE / 2 + rand_range(-400, 400)
        self.next_y = C.MAP_SIZE / 2 + rand_range(-400, 400)
        self.next_radius = self.current_radius
        self.target_radius = C.ZONE_PHASES[0]["radius"]
        self.timer = C.ZONE_PHASES[0]["wait"]
        self.state = "waiting"

    def update(self, dt: float, entities: List["Entity"], add_kill_feed_fn):
        if self.phase >= len(C.ZONE_PHASES): return
        phase = C.ZONE_PHASES[self.phase]
        self.timer -= dt
        if self.state == "waiting":
            if self.timer <= 0:
                self.state, self.timer, self.next_radius = "shrinking", phase["shrink"], phase["radius"]
                max_off = max(50, (self.current_radius - phase["radius"]) * 0.4)
                self.next_x = clamp(self.current_x + rand_range(-max_off, max_off), phase["radius"], C.MAP_SIZE - phase["radius"])
                self.next_y = clamp(self.current_y + rand_range(-max_off, max_off), phase["radius"], C.MAP_SIZE - phase["radius"])
        else:
            self.current_x = lerp(self.current_x, self.next_x, 0.02)
            self.current_y = lerp(self.current_y, self.next_y, 0.02)
            self.current_radius = lerp(self.current_radius, self.next_radius, 0.03)
            if self.timer <= 0:
                self.current_radius = phase["radius"]
                self.phase += 1
                if self.phase < len(C.ZONE_PHASES):
                    self.state, self.timer = "waiting", C.ZONE_PHASES[self.phase]["wait"]
        
        dmg = phase["damage"] * dt
        for e in entities:
            if not e.alive: continue
            if distance((e.x, e.y), (self.current_x, self.current_y)) > self.current_radius:
                e.health -= dmg
                e.hit_flash = 0.1
                if e.health <= 0:
                    e.health, e.alive = 0, False
                    add_kill_feed_fn(None, e, zone_kill=True)