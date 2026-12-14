import math
import pygame
from typing import List, Dict, Tuple, TYPE_CHECKING
from . import constants as C
from .utils import distance

if TYPE_CHECKING:
    from .game import Game

class HUD:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font_small = pygame.font.SysFont("courier", 12, bold=True)
        self.font_medium = pygame.font.SysFont("courier", 16, bold=True)
        self.font_large = pygame.font.SysFont("courier", 24, bold=True)
        self.font_huge = pygame.font.SysFont("courier", 32, bold=True)

    def draw(self, game: "Game"):
        self._draw_bottom_panel(game)
        self._draw_top_panel(game)
        self._draw_crosshair(game.mouse_pos)
        self._draw_minimap(game)
        self._draw_kill_feed(game.kill_feed)
        if game.pickup_notif: self._draw_pickup_notif(game.pickup_notif)
        if game.show_big_map: self._draw_big_map(game)

    def _draw_bottom_panel(self, game: "Game"):
        p = game.player
        x, y = 20, C.SCREEN_HEIGHT - 130
        pygame.draw.rect(self.screen, (0, 0, 0, 150), (x, y, 280, 110))
        pygame.draw.rect(self.screen, (85, 85, 85), (x, y, 280, 110), 1)
        
        self.screen.blit(self.font_small.render("HP", True, C.COLOR_GRAY), (x + 10, y + 10))
        pygame.draw.rect(self.screen, (50, 50, 50), (x + 40, y + 10, 200, 14))
        hp_color = C.COLOR_HEALTH_HIGH if p.health > 50 else C.COLOR_HEALTH_MED if p.health > 25 else C.COLOR_HEALTH_LOW
        pygame.draw.rect(self.screen, hp_color, (x + 40, y + 10, int(200 * p.health / p.max_health), 14))
        self.screen.blit(self.font_small.render(str(int(p.health)), True, C.COLOR_WHITE), (x + 245, y + 10))
        
        self.screen.blit(self.font_small.render("AR", True, C.COLOR_GRAY), (x + 10, y + 32))
        pygame.draw.rect(self.screen, (50, 50, 50), (x + 40, y + 32, 200, 10))
        pygame.draw.rect(self.screen, C.COLOR_ARMOR, (x + 40, y + 32, int(200 * p.armor / 3), 10))
        
        w = p.weapon_data
        self.screen.blit(self.font_medium.render(w["name"].upper(), True, w["color"]), (x + 10, y + 55))
        ammo_text = "RELOADING..." if p.reload_timer > 0 else f"{p.ammo[p.weapon]} / {w['magazine']}"
        ammo_surf = self.font_large.render(ammo_text, True, C.COLOR_WHITE)
        self.screen.blit(ammo_surf, (x + 270 - ammo_surf.get_width(), y + 52))
        
        for i in range(3):
            sx, sy = x + 10 + i * 90, y + 88
            if i == p.current_weapon:
                pygame.draw.rect(self.screen, (244, 196, 48, 80), (sx, sy, 80, 18))
                pygame.draw.rect(self.screen, C.COLOR_GOLD, (sx, sy, 80, 18), 1)
                color = C.COLOR_GOLD
            else:
                pygame.draw.rect(self.screen, (30, 30, 30), (sx, sy, 80, 18))
                pygame.draw.rect(self.screen, (85, 85, 85), (sx, sy, 80, 18), 1)
                color = (136, 136, 136)
            wname = C.WEAPONS[p.weapons[i]]["name"] if i < len(p.weapons) else "---"
            self.screen.blit(self.font_small.render(f"{i+1}:{wname}", True, color), (sx + 4, sy + 2))

    def _draw_top_panel(self, game: "Game"):
        x, y = C.SCREEN_WIDTH - 220, 20
        pygame.draw.rect(self.screen, (0, 0, 0, 150), (x, y, 200, 100))
        pygame.draw.rect(self.screen, (85, 85, 85), (x, y, 200, 100), 1)
        
        placement_surf = self.font_huge.render(str(game.placement), True, C.COLOR_GOLD)
        self.screen.blit(placement_surf, (x + 100 - placement_surf.get_width() // 2, y + 10))
        self.screen.blit(self.font_small.render("ALIVE", True, C.COLOR_GRAY), (x + 100 - 15, y + 48))
        self.screen.blit(self.font_medium.render(f"KILLS: {game.player.kills}", True, C.COLOR_WHITE), (x + 10, y + 75))
        
        if game.zone.phase < len(C.ZONE_PHASES):
            label = "ZONE IN" if game.zone.state == "waiting" else "SHRINKING"
            color = (102, 170, 255) if game.zone.state == "waiting" else (255, 102, 102)
            timer_surf = self.font_medium.render(f"{label}: {int(game.zone.timer) + 1}s", True, color)
            self.screen.blit(timer_surf, (x + 190 - timer_surf.get_width(), y + 75))

    def _draw_crosshair(self, mouse_pos: Tuple[int, int]):
        cx, cy = mouse_pos
        pygame.draw.line(self.screen, (200, 200, 200), (cx - 10, cy), (cx - 4, cy), 2)
        pygame.draw.line(self.screen, (200, 200, 200), (cx + 4, cy), (cx + 10, cy), 2)
        pygame.draw.line(self.screen, (200, 200, 200), (cx, cy - 10), (cx, cy - 4), 2)
        pygame.draw.line(self.screen, (200, 200, 200), (cx, cy + 4), (cx, cy + 10), 2)

    def _draw_minimap(self, game: "Game"):
        size, x, y = 180, C.SCREEN_WIDTH - 200, C.SCREEN_HEIGHT - 200
        pygame.draw.rect(self.screen, (0, 0, 0, 180), (x, y, size, size))
        pygame.draw.rect(self.screen, (100, 100, 100), (x, y, size, size), 2)
        scale = size / C.MAP_SIZE
        for b in game.buildings:
            pygame.draw.rect(self.screen, (85, 85, 85), (x + int(b["x"]*scale), y + int(b["y"]*scale), max(1, int(b["w"]*scale)), max(1, int(b["h"]*scale))))
        pygame.draw.circle(self.screen, C.COLOR_ZONE, (int(x + game.zone.current_x*scale), int(y + game.zone.current_y*scale)), int(game.zone.current_radius*scale), 2)
        for b in game.bots:
            if b.alive and (distance((b.x, b.y), (game.player.x, game.player.y)) < 500 or b.fire_cooldown > b.weapon_data["fire_rate"] - 0.2):
                pygame.draw.rect(self.screen, (255, 68, 68), (int(x + b.x*scale)-1, int(y + b.y*scale)-1, 2, 2))
        pygame.draw.circle(self.screen, C.COLOR_PLAYER, (int(x + game.player.x*scale), int(y + game.player.y*scale)), 3)

    def _draw_kill_feed(self, kill_feed: List[Dict]):
        y = 140
        for k in kill_feed:
            alpha = min(255, int(k["time"] * 255))
            text = f"☠ {k['victim']} [ZONE]" if k.get("zone") else f"{k['attacker']} ▶ {k['victim']}" if k.get("attacker") else f"☠ {k['victim']}"
            surf = self.font_medium.render(text, True, (255, 255, 255))
            surf.set_alpha(alpha)
            self.screen.blit(surf, (C.SCREEN_WIDTH - 30 - surf.get_width(), y))
            y += 20

    def _draw_pickup_notif(self, notif: Dict):
        alpha = min(255, int(notif["time"] * 255))
        surf = self.font_large.render(f"+ {notif['text']}", True, C.COLOR_GOLD)
        surf.set_alpha(alpha)
        self.screen.blit(surf, (C.SCREEN_WIDTH // 2 - surf.get_width() // 2, C.SCREEN_HEIGHT // 2 - 80))

    def _draw_big_map(self, game: "Game"):
        overlay = pygame.Surface((C.SCREEN_WIDTH, C.SCREEN_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        size, x, y = min(C.SCREEN_WIDTH, C.SCREEN_HEIGHT) * 0.8, (C.SCREEN_WIDTH - min(C.SCREEN_WIDTH, C.SCREEN_HEIGHT)*0.8)/2, (C.SCREEN_HEIGHT - min(C.SCREEN_WIDTH, C.SCREEN_HEIGHT)*0.8)/2
        pygame.draw.rect(self.screen, C.COLOR_BG, (x, y, size, size))
        pygame.draw.rect(self.screen, (136, 136, 136), (x, y, size, size), 3)
        scale = size / C.MAP_SIZE
        for b in game.buildings:
            pygame.draw.rect(self.screen, (85, 85, 85), (x + b["x"]*scale, y + b["y"]*scale, max(2, b["w"]*scale), max(2, b["h"]*scale)))
        pygame.draw.circle(self.screen, C.COLOR_ZONE, (int(x + game.zone.current_x*scale), int(y + game.zone.current_y*scale)), int(game.zone.current_radius*scale), 3)
        pygame.draw.circle(self.screen, C.COLOR_PLAYER, (int(x + game.player.x*scale), int(y + game.player.y*scale)), 6)
        self.screen.blit(self.font_medium.render("Press M to close", True, C.COLOR_WHITE), (C.SCREEN_WIDTH // 2 - 70, y - 25))