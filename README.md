# Factorogram Corp. — 開発者ガイド

## 起動

```bash
python main.py
```

テスト実行：

```bash
pytest tests.py -v
```

---

## ディレクトリ構成

```
factorogram/
├── main.py              # エントリポイント
├── tests.py             # ユニットテスト
├── game/
│   ├── tiles.py         # タイル定義・レジストリ
│   ├── state.py         # FactoryState (ゲーム状態)
│   ├── engine.py        # GameEngine (実行・評価)
│   └── maps.py          # マップ定義
└── ui/
    └── terminal.py      # ターミナルUI
```

---

## 拡張ガイド

### 新しいタイルを追加する

`game/tiles.py` に Tile を継承したクラスを追加して、TILE_REGISTRY に登録するだけ。

```python
class ChargeTile(Tile):
    """踏むと電力が回復するタイル"""
    id = "charger"
    label = "充電器"
    icon = "⚡"
    RECOVER = 20

    def on_enter(self, state):
        state.power = min(state.power + self.RECOVER, state.power_max)
        return f"⚡ 電力+{self.RECOVER}"

# 登録
TILE_REGISTRY["charger"] = ChargeTile
```

### 新しいAPIコマンドを追加する

`game/engine.py` の `_build_api()` に関数を追加する。

```python
def scan() -> str:
    """周囲タイルを調べる"""
    s = self.state
    neighbors = {
        "up":    self.tile_at(s.px, s.py - 1).id,
        "down":  self.tile_at(s.px, s.py + 1).id,
        "left":  self.tile_at(s.px - 1, s.py).id,
        "right": self.tile_at(s.px + 1, s.py).id,
    }
    result.add(f"🔍 scan: {neighbors}", "info")
    return neighbors

# dict に追加
return { ..., "scan": scan }
```

### 新しいマップを追加する

`game/maps.py` に MapDef を追加して ALL_MAPS に登録する。

```python
MY_MAP = MapDef(
    name="My Map",
    description="説明",
    grid=[
        ["miner", "charger", "factory"],
        ["empty", "belt",    "shipping"],
    ],
    start=(0, 0),
    power_start=80,
)
ALL_MAPS["my_map"] = MY_MAP
```

### GUIを追加する

`ui/` に新しいモジュールを作り、`GameEngine` を受け取るだけ。
エンジンは UI に依存しないので、Pygame / tkinter / Web どれでも差し替え可能。

```python
# ui/pygame_ui.py
class PygameUI:
    def __init__(self, engine: GameEngine): ...
    def run(self): ...
```

---

## スコア式

```
score = shipped / (power_consumed × time) × 1000
```

- 電力をなるべく使わない
- 短いターン数で終わらせる
- 多く出荷する

この3つがトレードオフになっている。
