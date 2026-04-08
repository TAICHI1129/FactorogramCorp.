"""
ゲームエンジン

評価・実行・スコア計算を担う中心モジュール。
UI には依存しない（テスト・CLI・GUIどこからでも使える）。
"""

from __future__ import annotations

from game.maps import MapDef, DEFAULT_MAP
from game.state import FactoryState
from game.tiles import get_tile, Tile, TileAction

MOVE_POWER_COST = 2


class ExecutionResult:
    """1ターンの実行結果"""

    def __init__(self) -> None:
        self.logs: list[tuple[str, str]] = []   # (message, level)
        self.success: bool = True
        self.error: str | None = None

    def add(self, msg: str, level: str = "info") -> None:
        self.logs.append((msg, level))


class GameEngine:
    """
    ゲームエンジン本体。

    UI はこのクラスのメソッドだけを呼び出す:
        engine.execute(code)   → ExecutionResult
        engine.reset()
        engine.state           → FactoryState (読み取り専用として使う)
        engine.grid            → Tile の 2D リスト
    """

    def __init__(self, map_def: MapDef = DEFAULT_MAP) -> None:
        self.map_def = map_def
        self._grid: list[list[Tile]] = self._build_grid(map_def)
        self.state = FactoryState(
            px=map_def.start[0],
            py=map_def.start[1],
            power=map_def.power_start,
            power_max=map_def.power_start,
        )
        self.day: int = 1
        self.history: list[FactoryState] = []

    # ----------------------------------------------------------
    # パブリックAPI
    # ----------------------------------------------------------

    def reset(self) -> None:
        """ゲームをリセット"""
        self.__init__(self.map_def)

    def change_map(self, map_def: MapDef) -> None:
        """マップを切り替えてリセット"""
        self.map_def = map_def
        self.__init__(map_def)

    def execute(self, user_code: str) -> ExecutionResult:
        """
        ユーザーコードを安全に実行してターンを進める。

        Parameters
        ----------
        user_code : str
            プレイヤーが書いた Python 風コード

        Returns
        -------
        ExecutionResult
        """
        result = ExecutionResult()
        self.history.append(self.state.clone())

        # プレイヤーに公開する API を組み立てる
        api = self._build_api(result)

        # 安全な実行環境
        safe_builtins = {
            "range": range,
            "len": len,
            "abs": abs,
            "min": min,
            "max": max,
            "print": lambda *a: result.add(" ".join(str(x) for x in a), "print"),
        }
        exec_globals = {"__builtins__": safe_builtins}
        exec_globals.update(api)

        try:
            exec(compile(user_code, "<player_code>", "exec"), exec_globals)
        except Exception as e:
            result.success = False
            result.error = str(e)
            result.add(f"❌ エラー: {e}", "error")

        self.day += 1
        return result

    def tile_at(self, col: int, row: int) -> Tile:
        if 0 <= row < len(self._grid) and 0 <= col < len(self._grid[row]):
            return self._grid[row][col]
        return get_tile("empty")

    def current_tile(self) -> Tile:
        return self.tile_at(self.state.px, self.state.py)

    # ----------------------------------------------------------
    # プレイヤー API の実装
    # ----------------------------------------------------------

    def _build_api(self, result: ExecutionResult) -> dict:
        """
        プレイヤーコードに渡す関数辞書を返す。
        新しいコマンドを追加する場合はここに追加する。
        """
        def move(dx: int, dy: int) -> bool:
            s = self.state
            if s.power < MOVE_POWER_COST:
                result.add("❌ 電力不足 (move)", "error")
                return False
            nx, ny = s.px + dx, s.py + dy
            if not (0 <= ny < len(self._grid) and 0 <= nx < len(self._grid[ny])):
                result.add(f"❌ 範囲外へ移動できません: ({nx},{ny})", "error")
                return False
            s.px, s.py = nx, ny
            s.power -= MOVE_POWER_COST
            s.time += 1
            msg = f"→ move({dx},{dy})  電力-{MOVE_POWER_COST}"
            # タイル進入イベント
            enter_msg = self.tile_at(nx, ny).on_enter(s)
            if enter_msg:
                msg += f" [{enter_msg}]"
            result.add(msg, "info")
            return True

        def mine() -> bool:
            return self._dispatch_action("mine", result)

        def craft() -> bool:
            return self._dispatch_action("craft", result)

        def shipping() -> bool:
            return self._dispatch_action("shipping", result)

        def status() -> dict:
            """現在の状態を辞書で返す（コード内で条件分岐に使える）"""
            s = self.state
            return {
                "ore": s.ore,
                "product": s.product,
                "power": s.power,
                "time": s.time,
                "shipped": s.shipped,
                "pos": (s.px, s.py),
                "tile": self.current_tile().id,
            }

        return {
            "move": move,
            "mine": mine,
            "craft": craft,
            "shipping": shipping,
            "status": status,
        }

    def _dispatch_action(self, action: str, result: ExecutionResult) -> bool:
        """現在タイルの on_action を呼び出す"""
        tile = self.current_tile()
        outcome: TileAction = tile.on_action(action, self.state)
        level = "ok" if outcome.success else "error"
        result.add(outcome.message, level)
        return outcome.success

    # ----------------------------------------------------------
    # 内部ヘルパー
    # ----------------------------------------------------------

    @staticmethod
    def _build_grid(map_def: MapDef) -> list[list[Tile]]:
        return [
            [get_tile(cell) for cell in row]
            for row in map_def.grid
        ]

    @property
    def grid(self) -> list[list[Tile]]:
        return self._grid
