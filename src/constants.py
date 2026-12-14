import math

SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
FPS = 60
TITLE = "APEX DROP - Battle Royale"
MAP_SIZE = 3200
TILE_SIZE = 200

PLAYER_RADIUS = 14
PLAYER_BASE_SPEED = 180
PLAYER_SPRINT_MULT = 1.5
PLAYER_CROUCH_MULT = 0.55
PLAYER_MAX_HEALTH = 100

WEAPONS = {
    "pistol": {"name": "Pistol", "damage": 18, "fire_rate": 0.25, "range": 450, "spread": 0.04, "magazine": 12, "reload_time": 1.2, "bullet_speed": 18, "pellets": 1, "color": (200, 200, 200)},
    "ar": {"name": "AR", "damage": 22, "fire_rate": 0.09, "range": 700, "spread": 0.07, "magazine": 30, "reload_time": 2.0, "bullet_speed": 22, "pellets": 1, "color": (244, 196, 48)},
    "shotgun": {"name": "Shotgun", "damage": 11, "fire_rate": 0.75, "range": 320, "spread": 0.28, "magazine": 6, "reload_time": 2.5, "bullet_speed": 16, "pellets": 7, "color": (212, 106, 23)},
    "sniper": {"name": "Sniper", "damage": 90, "fire_rate": 1.1, "range": 1400, "spread": 0.005, "magazine": 5, "reload_time": 2.8, "bullet_speed": 30, "pellets": 1, "color": (106, 207, 255)},
}

ZONE_PHASES = [
    {"wait": 25, "shrink": 30, "radius": 1400, "damage": 1},
    {"wait": 20, "shrink": 25, "radius": 950, "damage": 2},
    {"wait": 18, "shrink": 22, "radius": 600, "damage": 4},
    {"wait": 15, "shrink": 18, "radius": 320, "damage": 8},
    {"wait": 10, "shrink": 15, "radius": 80, "damage": 16},
    {"wait": 5, "shrink": 10, "radius": 0, "damage": 30},
]

COLOR_BG = (26, 36, 24)
COLOR_BUILDING = (58, 58, 58)
COLOR_BUILDING_BORDER = (85, 85, 85)
COLOR_TREE_DARK = (30, 58, 30)
COLOR_TREE_LIGHT = (45, 90, 45)
COLOR_PLAYER = (74, 170, 255)
COLOR_ZONE = (80, 160, 255)
COLOR_BULLET = (255, 235, 59)
COLOR_HEALTH_HIGH = (68, 204, 68)
COLOR_HEALTH_MED = (204, 204, 68)
COLOR_HEALTH_LOW = (204, 68, 68)
COLOR_ARMOR = (102, 153, 204)
COLOR_GOLD = (244, 196, 48)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_GRAY = (150, 150, 150)

LOOT_COLORS = {"ar": (244, 196, 48), "shotgun": (212, 106, 23), "sniper": (106, 207, 255), "ammo": (170, 170, 170), "medkit": (228, 68, 68), "armor1": (102, 170, 102), "armor2": (102, 153, 204), "armor3": (204, 102, 204)}

BOT_COUNT = 49
BOT_VISION_RANGE = 700
BOT_LOOT_RANGE = 600
BOT_PICKUP_RANGE = 25
BOT_MIN_SKILL = 0.4
BOT_MAX_SKILL = 0.95