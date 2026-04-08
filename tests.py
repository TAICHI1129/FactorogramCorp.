"""
ユニットテスト — pytest で実行: pytest tests.py -v
"""

import pytest
from game.engine import GameEngine
from game.maps import DEFAULT_MAP, LONG_MAP
from game.tiles import MinerTile, FactoryTile, ShippingTile


# ------------------------------------------------------------------
# エンジン基本動作
# ------------------------------------------------------------------

class TestMovement:
    def setup_method(self):
        self.engine = GameEngine(DEFAULT_MAP)

    def test_move_right(self):
        result = self.engine.execute("move(1, 0)")
        assert self.engine.state.px == 1
        assert self.engine.state.py == 0
        assert result.success

    def test_move_out_of_bounds(self):
        result = self.engine.execute("move(-1, 0)")
        assert self.engine.state.px == 0   # 動いていない
        assert not result.success or any("範囲外" in m for m, _ in result.logs)

    def test_move_costs_power(self):
        before = self.engine.state.power
        self.engine.execute("move(1, 0)")
        assert self.engine.state.power == before - 2

    def test_move_no_power(self):
        self.engine.state.power = 0
        result = self.engine.execute("move(1, 0)")
        assert self.engine.state.px == 0   # 動いていない


class TestMine:
    def setup_method(self):
        self.engine = GameEngine(DEFAULT_MAP)   # 開始位置 (0,0) = miner

    def test_mine_gains_ore(self):
        self.engine.execute("mine()")
        assert self.engine.state.ore == 3

    def test_mine_wrong_tile(self):
        self.engine.state.px = 1   # belt タイル
        self.engine.execute("mine()")
        assert self.engine.state.ore == 0

    def test_mine_no_power(self):
        self.engine.state.power = 3   # 5未満
        self.engine.execute("mine()")
        assert self.engine.state.ore == 0


class TestCraftAndShip:
    def setup_method(self):
        self.engine = GameEngine(DEFAULT_MAP)

    def _go_to_factory(self):
        # (0,0) -> (1,0) -> (2,0)
        self.engine.execute("move(1, 0); move(1, 0)")

    def _go_to_shipping(self):
        # (2,0) -> (2,1)
        self.engine.execute("move(0, 1)")

    def test_full_pipeline(self):
        self.engine.execute("mine(); mine()")   # 鉱石6
        self._go_to_factory()
        self.engine.execute("craft(); craft()")  # 製品2
        self._go_to_shipping()
        self.engine.execute("shipping()")
        assert self.engine.state.shipped == 2
        assert self.engine.state.product == 0

    def test_craft_without_ore(self):
        self._go_to_factory()
        self.engine.execute("craft()")
        assert self.engine.state.product == 0

    def test_shipping_without_product(self):
        self._go_to_shipping()
        before = self.engine.state.shipped
        self.engine.execute("shipping()")
        assert self.engine.state.shipped == before


class TestScore:
    def test_score_zero_initially(self):
        engine = GameEngine(DEFAULT_MAP)
        assert engine.state.score == 0.0

    def test_score_increases_with_shipping(self):
        engine = GameEngine(DEFAULT_MAP)
        # 最短でパイプライン完走
        engine.execute("""
mine()
mine()
move(1, 0)
move(1, 0)
craft()
craft()
move(0, 1)
shipping()
""")
        assert engine.state.score > 0


class TestSafeExec:
    def setup_method(self):
        self.engine = GameEngine(DEFAULT_MAP)

    def test_import_blocked(self):
        result = self.engine.execute("import os")
        assert not result.success

    def test_open_blocked(self):
        result = self.engine.execute("open('/etc/passwd')")
        assert not result.success

    def test_print_works(self):
        result = self.engine.execute("print('hello')")
        assert any("hello" in m for m, _ in result.logs)

    def test_loop_works(self):
        result = self.engine.execute("for i in range(3): mine()")
        assert self.engine.state.ore == 9   # 3回mine = 9

    def test_status_in_code(self):
        code = """
s = status()
if s['ore'] == 0:
    mine()
"""
        self.engine.execute(code)
        assert self.engine.state.ore == 3


class TestMapSwitch:
    def test_change_map_resets_state(self):
        engine = GameEngine(DEFAULT_MAP)
        engine.execute("mine()")
        engine.change_map(LONG_MAP)
        assert engine.state.ore == 0
        assert engine.state.power == LONG_MAP.power_start


class TestTiles:
    def test_miner_tile_action(self):
        from game.state import FactoryState
        tile = MinerTile()
        state = FactoryState(power=100)
        result = tile.on_action("mine", state)
        assert result.success
        assert state.ore == 3

    def test_factory_needs_ore(self):
        from game.state import FactoryState
        tile = FactoryTile()
        state = FactoryState(power=100, ore=0)
        result = tile.on_action("craft", state)
        assert not result.success

    def test_shipping_clears_product(self):
        from game.state import FactoryState
        tile = ShippingTile()
        state = FactoryState(power=100, product=5)
        result = tile.on_action("shipping", state)
        assert result.success
        assert state.product == 0
        assert state.shipped == 5
