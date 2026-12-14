"""Bot spawning for APEX DROP.

Places BOT_COUNT bots around the map edges (matching the JS reference) and
gives ~30% of them a starting weapon. Returns a list of Bot instances.
"""
import random
from typing import List

from .entities import Bot
from . import constants as C
from .utils import rand_range, rand_int


def spawn_bots() -> List[Bot]:
    bots: List[Bot] = []
    starting_weapons = ["ar", "shotgun", "sniper"]
    for i in range(C.BOT_COUNT):
        edge = rand_int(0, 3)
        if edge == 0:  # top edge
            x, y = rand_range(100, C.MAP_SIZE - 100), rand_range(100, 300)
        elif edge == 1:  # bottom edge
            x, y = rand_range(100, C.MAP_SIZE - 100), rand_range(C.MAP_SIZE - 300, C.MAP_SIZE - 100)
        elif edge == 2:  # left edge
            x, y = rand_range(100, 300), rand_range(100, C.MAP_SIZE - 100)
        else:  # right edge
            x, y = rand_range(C.MAP_SIZE - 300, C.MAP_SIZE - 100), rand_range(100, C.MAP_SIZE - 100)

        bot = Bot(x, y, i + 1)
        if random.random() < 0.3:
            w = random.choice(starting_weapons)
            bot.weapons = [w]
            bot.ammo[w] = C.WEAPONS[w]["magazine"]
        bots.append(bot)
    return bots
