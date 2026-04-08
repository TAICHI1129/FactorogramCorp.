import math

class GameEngine:
    def __init__(self):
        self.state = GameState()
        self._grid = self._create_grid(20, 15)

        self._api = {
            "move": self._move,
            "power": self._power,
            "shipping": self._shipping,
        }

    def _create_grid(self, w, h):
        return [[None for _ in range(w)] for _ in range(h)]

    @property
    def grid(self):
        return self._grid

    def update(self, dt):
        # スコア更新
        self.state.score += dt * (self.state.product + 1)

    # ========================
    # コード実行（制限付き）
    # ========================
    def execute(self, code: str):
        safe_globals = {
            "__builtins__": {},
        }

        safe_locals = dict(self._api)

        try:
            exec(code, safe_globals, safe_locals)
        except Exception as e:
            self.state.last_error = str(e)

    # ========================
    # API（ゲーム操作）
    # ========================
    def _move(self):
        self.state.px += 1

    def _power(self):
        self.state.power += 10

    def _shipping(self):
        if self.state.ore > 0:
            self.state.ore -= 1
            self.state.product += 1

    # ========================
    # 設置
    # ========================
    def place(self, name, x, y):
        if 0 <= y < len(self._grid) and 0 <= x < len(self._grid[0]):
            self._grid[y][x] = Tile(name)


class GameState:
    def __init__(self):
        self.px = 1
        self.py = 1

        self.ore = 10
        self.power = 0
        self.product = 0

        self.score = 0.0
        self.last_error = ""


class Tile:
    def __init__(self, name):
        self.name = name