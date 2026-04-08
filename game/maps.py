"""
マップ定義

新しいマップを追加するには MapDef を作るだけ。
"""

from dataclasses import dataclass


@dataclass
class MapDef:
    name: str
    grid: list[list[str]]   # grid[row][col]
    start: tuple[int, int]  # (col, row)
    power_start: int = 100
    description: str = ""


# ============================================================
# マップ集
# ============================================================

DEFAULT_MAP = MapDef(
    name="Tutorial",
    description="基本マップ。まず mine→craft→shipping を試そう",
    grid=[
        ["miner", "belt", "factory"],
        ["empty", "empty", "shipping"],
    ],
    start=(0, 0),
    power_start=100,
)

LONG_MAP = MapDef(
    name="Long Line",
    description="ベルトが長い。移動コストを意識しよう",
    grid=[
        ["miner", "belt", "belt", "belt", "factory", "belt", "shipping"],
    ],
    start=(0, 0),
    power_start=150,
)

MULTI_MINE_MAP = MapDef(
    name="Multi Mine",
    description="採掘場が複数。効率的なルートを見つけよう",
    grid=[
        ["miner", "empty", "miner"],
        ["belt",  "belt",  "belt"],
        ["factory", "belt", "shipping"],
    ],
    start=(0, 0),
    power_start=120,
)

ALL_MAPS: dict[str, MapDef] = {
    "tutorial":   DEFAULT_MAP,
    "long_line":  LONG_MAP,
    "multi_mine": MULTI_MINE_MAP,
}
