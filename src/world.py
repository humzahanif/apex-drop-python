import random
from typing import List, Dict, Tuple
from . import constants as C
from .entities import Loot
from .utils import rand_range, rand_int

def generate_world() -> Tuple[List[Dict], List[Dict], List[Loot]]:
    buildings = _generate_buildings()
    trees = _generate_trees(buildings)
    loot = _generate_loot(buildings)
    return buildings, trees, loot

def _generate_buildings() -> List[Dict]:
    buildings = []
    towns = [{"x": 500, "y": 500, "count": 8}, {"x": 2700, "y": 500, "count": 8}, {"x": 500, "y": 2700, "count": 8}, {"x": 2700, "y": 2700, "count": 8}, {"x": 1600, "y": 1600, "count": 14}, {"x": 1600, "y": 600, "count": 6}, {"x": 600, "y": 1600, "count": 6}, {"x": 2600, "y": 1600, "count": 6}, {"x": 1600, "y": 2600, "count": 6}]
    for town in towns:
        for _ in range(town["count"]):
            w, h = rand_range(60, 140), rand_range(60, 140)
            x, y = town["x"] + rand_range(-250, 250), town["y"] + rand_range(-250, 250)
            if not _overlaps_any(buildings, x, y, w, h): buildings.append({"x": x, "y": y, "w": w, "h": h})
    for _ in range(40):
        w, h = rand_range(40, 90), rand_range(40, 90)
        x, y = rand_range(100, C.MAP_SIZE-100), rand_range(100, C.MAP_SIZE-100)
        if not _overlaps_any(buildings, x, y, w, h): buildings.append({"x": x, "y": y, "w": w, "h": h})
    return buildings

def _overlaps_any(buildings: List[Dict], x: float, y: float, w: float, h: float) -> bool:
    for b in buildings:
        if x < b["x"] + b["w"] + 20 and x + w + 20 > b["x"] and y < b["y"] + b["h"] + 20 and y + h + 20 > b["y"]: return True
    return False

def _generate_trees(buildings: List[Dict]) -> List[Dict]:
    trees = []
    for _ in range(400):
        x, y = rand_range(50, C.MAP_SIZE-50), rand_range(50, C.MAP_SIZE-50)
        if not any(b["x"]-20 < x < b["x"]+b["w"]+20 and b["y"]-20 < y < b["y"]+b["h"]+20 for b in buildings):
            trees.append({"x": x, "y": y, "r": rand_range(12, 22)})
    return trees

def _generate_loot(buildings: List[Dict]) -> List[Loot]:
    loot = []
    types = ["ar", "shotgun", "sniper", "ammo", "ammo", "medkit", "medkit", "armor1", "armor2", "armor3"]
    for b in buildings:
        for _ in range(rand_int(1, 3)):
            loot.append(Loot(b["x"] + rand_range(10, b["w"]-10), b["y"] + rand_range(10, b["h"]-10), random.choice(types)))
    for _ in range(120):
        loot.append(Loot(rand_range(100, C.MAP_SIZE-100), rand_range(100, C.MAP_SIZE-100), random.choice(types)))
    return loot