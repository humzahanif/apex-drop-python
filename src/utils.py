import math
import random
from typing import Tuple

def rand_range(a: float, b: float) -> float:
    return a + random.random() * (b - a)

def rand_int(a: int, b: int) -> int:
    return random.randint(a, b)

def distance(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])

def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t