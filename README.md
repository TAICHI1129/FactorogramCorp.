# Factorogram Corp. 🤖🏭

**Factorogram Corp.** は、Pythonコードを書いてロボットを制御し、
効率的な生産ラインを構築する2Dシミュレーションゲームです。

現在は **PygameによるGUI版** に対応しており、
コードを書いてリアルタイムに動作を確認できます。

---

## 1. コンセプト

プレイヤーの目的は、マップ上の「採掘」「生産」「出荷」を最適化し、最大スコアを獲得することです。

スコアは単純な量ではなく、以下の効率で評価されます：

```
Score = Total Shipped / (Power Consumed × Time) × 1000
```

* 電力を節約する
* 無駄な移動を減らす
* 短時間で大量生産する

この3つのバランスが重要です。

---

## 2. クイックスタート

### 起動方法

```bash
pip install pygame
python main.py
```

---

## 3. 基本操作（GUI）

### 🎮 操作一覧

| 操作           | 内容     |
| ------------ | ------ |
| マウスクリック      | 工場を配置  |
| Ctrl + Enter | コード実行  |
| Enter        | 改行     |
| Backspace    | 削除     |
| 矢印キー         | カーソル移動 |
| 1 / 2 / 3    | 速度変更   |

---

## 4. コードエディタ

画面右側のエディタでPythonコードを入力し、
**Ctrl + Enter** で実行します。

### 例：

```python
move()
move()
power()
shipping()
```

または：

```python
for i in range(10):
    move()
```

---

## 5. プレイヤーAPI

使用可能な関数：

| 関数           | 説明       |
| ------------ | -------- |
| `move()`     | プレイヤーを移動 |
| `power()`    | 電力を増加    |
| `shipping()` | 製品を出荷    |

※ セキュリティのため、`import` やファイル操作は制限されています。

---

## 6. プロジェクト構成

```
FactorogramCorp/
├── main.py
├── game/
│   ├── engine.py
│   ├── state.py
│   └── grid.py
└── ui/
    ├── pygame_ui.py
```

---

## 7. アーキテクチャ

本プロジェクトは完全に分離された設計になっています：

* **GameEngine**：ロジック・状態管理
* **UI（Pygame）**：描画・入力
* **コード実行**：安全なサンドボックス

👉 UIは完全に差し替え可能です。

---

## 8. 開発者向け拡張

### API追加

`engine.py` の API辞書に関数を追加：

```python
self._api["scan"] = self._scan
```

---

### タイル追加

```python
class NewTile:
    def __init__(self, name):
        self.name = name
```

---

### UI差し替え

```python
ui = PygameUI(engine)
ui.run()
```

---

## 9. セキュリティ

ユーザーコードは `exec()` により実行されますが：

* `__builtins__` を制限
* 外部アクセス不可

安全なサンドボックス環境で動作します。

---

## 10. 今後の予定

* ベルトコンベア実装
* アイテム可視化
* 電力ネットワーク
* コードエディタ強化（シンタックスハイライト）

---

## まとめ

Factorogram Corp. は：

* プログラミング
* 最適化
* シミュレーション

を組み合わせたゲームフレームワークです。