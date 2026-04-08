"""
工場の状態を管理するデータクラス
"""

from dataclasses import dataclass, field


@dataclass
class FactoryState:
    ore: int = 0
    product: int = 0
    power: int = 100
    power_max: int = 100
    time: int = 0
    shipped: int = 0

    # プレイヤー座標 (col, row)
    px: int = 0
    py: int = 0

    # 追加できる汎用ストレージ（拡張タイル用）
    extra: dict = field(default_factory=dict)

    def clone(self) -> "FactoryState":
        return FactoryState(
            ore=self.ore,
            product=self.product,
            power=self.power,
            power_max=self.power_max,
            time=self.time,
            shipped=self.shipped,
            px=self.px,
            py=self.py,
            extra=self.extra.copy(),
        )

    @property
    def score(self) -> float:
        """スコア = 出荷量 ÷ (消費電力 × 時間) × 1000
        
        消費電力 = 初期電力 - 現在電力
        時間が0または消費電力が0以下の場合はスコア0を返す
        """
        consumed = self.power_max - self.power
        if consumed <= 0 or self.time <= 0:
            return 0.0
        return (self.shipped / (consumed * self.time)) * 1000

    def __repr__(self) -> str:
        return (
            f"FactoryState(ore={self.ore}, product={self.product}, "
            f"power={self.power}/{self.power_max}, time={self.time}, "
            f"shipped={self.shipped}, pos=({self.px},{self.py}))"
        )