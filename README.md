# Factorogram Corp. 🤖🏭

**Factorogram Corp.** は、Pythonコードを書いてロボットを制御し、限られたリソース（電力・時間）の中で効率的な生産ラインを構築するシミュレーションゲーム・フレームワークです。

## 1. コンセプト
プレイヤーの目的は、マップ上の「採掘場」「工場」「出荷場」を効率よく移動し、最大スコアを獲得することです。
スコアは単なる出荷量ではなく、**「いかに少ない消費電力と短い時間で多く出荷したか」**という効率性で評価されます。

$$Score = \frac{Total Shipped}{(Power Consumed \times Total Time)} \times 1000$$

---

## 2. クイックスタート

### 実行方法
メインプログラムを起動すると、ターミナルベースのUIが立ち上がります。
```bash
python main.py
```

### 基本操作
ターミナル上で以下のコマンドを入力して操作します。
* **`run`**: 複数行のPythonコードを入力して実行します（空行2回で確定）。
* **`reset`**: ゲームの状態を初期化します。
* **`map <name>`**: マップを切り替えます（例: `map long_line`）。
* **`help`**: 利用可能なAPI一覧を表示します。

---

## 3. プレイヤーAPI
`run`モードや直接入力で、以下のPython関数を使用してロボットを操作できます。

| 関数 | 説明 | コスト/効果 |
| :--- | :--- | :--- |
| `move(dx, dy)` | 指定した相対座標へ移動します。 | 電力 -2 |
| `mine()` | 採掘場で鉱石を取得します。 | 電力 -5 / 鉱石 +3 |
| `craft()` | 工場で製品を製造します。 | 電力 -10 / 鉱石 -2 / 製品 +1 |
| `shipping()` | 出荷場で製品をすべて出荷します。 | 電力 -3 / 出荷完了 |
| `status()` | 現在の電力、座標、所持品を`dict`で返します。 | コストなし |

---

## 4. プロジェクト構成
システムは役割ごとにモジュール化されており、UIに依存しない設計になっています。

* `main.py`: エントリポイント。エンジンとUIを紐付けます。
* `game/engine.py`: コアロジック。コードの実行環境（サンドボックス）を提供します。
* `game/tiles.py`: 各マスの挙動定義。新しい施設の追加はここで行います。
* `game/state.py`: ゲーム内の変数（電力、在庫など）を管理するデータクラス。
* `game/maps.py`: マップレイアウトと初期設定の定義。
* `ui/terminal.py`: ANSIカラー対応のターミナル用インターフェース。

---

## 5. 開発者向け拡張ガイド

### 新しいタイルの追加
`game/tiles.py` で `Tile` クラスを継承し、`TILE_REGISTRY` に登録します。
```python
class RepairTile(Tile):
    id = "repair"
    label = "修理場"
    icon = "🔧"
    # on_enter や on_action をオーバーライドして機能を実装
```

### ユニットテストの実行
システムの整合性を保つため、`pytest` を使用したテストが用意されています。
```bash
pytest tests.py -v
```

---

## 6. セキュリティ
プレイヤーが入力したコードは、`exec()` を使用して実行されますが、`__builtins__` を制限することで `os` や `open` などの危険なインポートやファイル操作ができないよう安全策が講じられています。

---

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
