"""
タイル定義

新しいタイルを追加するには:
1. Tile クラスを継承して on_enter / on_action をオーバーライドする
2. TILE_REGISTRY に登録する
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.state import FactoryState


@dataclass
class TileAction:
    """タイルで実行されたアクションの結果"""
    success: bool
    message: str
    power_cost: int = 0
    time_cost: int = 0


class Tile:
    """すべてのタイルの基底クラス"""

    id: str = "base"
    label: str = "タイル"
    icon: str = "?"

    def on_enter(self, state: "FactoryState") -> str | None:
        """プレイヤーがタイルに入ったとき（任意でメッセージを返す）"""
        return None

    def on_action(self, action: str, state: "FactoryState") -> TileAction:
        """このタイルで action を実行しようとした（デフォルトは失敗）"""
        return TileAction(False, f"ここでは '{action}' は使えません")


class EmptyTile(Tile):
    id = "empty"
    label = "空き地"
    icon = "　"


class MinerTile(Tile):
    id = "miner"
    label = "採掘場"
    icon = "⛏"

    ORE_PER_MINE = 3
    POWER_COST = 5

    def on_action(self, action: str, state: "FactoryState") -> TileAction:
        if action != "mine":
            return super().on_action(action, state)
        if state.power < self.POWER_COST:
            return TileAction(False, "電力不足 (mine)", power_cost=0)
        state.ore += self.ORE_PER_MINE
        state.power -= self.POWER_COST
        state.time += 1
        return TileAction(
            True,
            f"⛏ 採掘: 鉱石+{self.ORE_PER_MINE}  (電力-{self.POWER_COST})",
            power_cost=self.POWER_COST,
            time_cost=1,
        )


class BeltTile(Tile):
    id = "belt"
    label = "ベルト"
    icon = "→"

    def on_enter(self, state: "FactoryState") -> str | None:
        return "ベルト上を通過"


class FactoryTile(Tile):
    id = "factory"
    label = "工場"
    icon = "🏭"

    ORE_REQUIRED = 2
    POWER_COST = 10

    def on_action(self, action: str, state: "FactoryState") -> TileAction:
        if action != "craft":
            return super().on_action(action, state)
        if state.ore < self.ORE_REQUIRED:
            return TileAction(False, f"鉱石が足りません ({self.ORE_REQUIRED}個必要)")
        if state.power < self.POWER_COST:
            return TileAction(False, "電力不足 (craft)")
        state.ore -= self.ORE_REQUIRED
        state.product += 1
        state.power -= self.POWER_COST
        state.time += 1
        return TileAction(
            True,
            f"🏭 製造: 製品+1  (電力-{self.POWER_COST})",
            power_cost=self.POWER_COST,
            time_cost=1,
        )


class ShippingTile(Tile):
    id = "shipping"
    label = "出荷場"
    icon = "📦"

    POWER_COST = 3

    def on_action(self, action: str, state: "FactoryState") -> TileAction:
        if action != "shipping":
            return super().on_action(action, state)
        if state.product < 1:
            return TileAction(False, "出荷できる製品がありません")
        if state.power < self.POWER_COST:
            return TileAction(False, "電力不足 (shipping)")
        n = state.product
        state.shipped += n
        state.product = 0
        state.power -= self.POWER_COST
        state.time += 1
        return TileAction(
            True,
            f"📦 出荷: {n}個出荷！(電力-{self.POWER_COST})",
            power_cost=self.POWER_COST,
            time_cost=1,
        )


# ============================================================
# タイルレジストリ — 新しいタイルはここに追加するだけ
# ============================================================
TILE_REGISTRY: dict[str, type[Tile]] = {
    "empty":    EmptyTile,
    "miner":    MinerTile,
    "belt":     BeltTile,
    "factory":  FactoryTile,
    "shipping": ShippingTile,
}


def get_tile(tile_id: str) -> Tile:
    """ID からタイルインスタンスを取得（未登録なら EmptyTile）"""
    cls = TILE_REGISTRY.get(tile_id, EmptyTile)
    return cls()
