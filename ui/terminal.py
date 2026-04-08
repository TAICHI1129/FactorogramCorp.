"""
ターミナルUI

readline でコードを複数行入力 → 実行 → 結果表示のループ。
"""

from __future__ import annotations

import os
import textwrap
from game.engine import GameEngine, ExecutionResult
from game.maps import ALL_MAPS


# ANSI カラー（環境が対応していなければ無効化）
_USE_COLOR = os.name != "nt" or os.environ.get("COLORTERM")

def _c(code: str, text: str) -> str:
    if not _USE_COLOR:
        return text
    return f"\033[{code}m{text}\033[0m"

RED    = lambda t: _c("31", t)
GREEN  = lambda t: _c("32", t)
YELLOW = lambda t: _c("33", t)
CYAN   = lambda t: _c("36", t)
BOLD   = lambda t: _c("1",  t)
DIM    = lambda t: _c("2",  t)


class TerminalUI:
    """ターミナルでゲームを動かす UI"""

    SEPARATOR = "─" * 52

    def __init__(self, engine: GameEngine) -> None:
        self.engine = engine

    # ----------------------------------------------------------
    # メインループ
    # ----------------------------------------------------------

    def run(self) -> None:
        self._print_welcome()
        while True:
            self._print_world()
            self._print_stats()

            cmd = input(f"\n{BOLD('> ')}").strip()

            if not cmd:
                continue
            elif cmd in ("q", "quit", "exit"):
                print(DIM("終了します。お疲れ様でした！"))
                break
            elif cmd == "help":
                self._print_help()
            elif cmd.startswith("map "):
                self._change_map(cmd[4:].strip())
            elif cmd == "reset":
                self.engine.reset()
                print(GREEN("リセットしました"))
            elif cmd == "history":
                self._print_history()
            elif cmd == "run":
                code = self._collect_code()
                if code:
                    result = self.engine.execute(code)
                    self._print_result(result)
            else:
                # 1行コードとして実行
                result = self.engine.execute(cmd)
                self._print_result(result)

    # ----------------------------------------------------------
    # 表示
    # ----------------------------------------------------------

    def _print_welcome(self) -> None:
        print(BOLD("\n  Factorogram Corp."))
        print(DIM("  少ない電力・短時間で最大出荷を目指せ\n"))
        print(DIM("  コマンド: run / reset / map <name> / history / help / quit"))
        print(DIM(f"  マップ: {self.engine.map_def.name} — {self.engine.map_def.description}\n"))

    def _print_world(self) -> None:
        print(f"\n{DIM(self.SEPARATOR)}")
        print(f"  {BOLD('Day ' + str(self.engine.day))}  マップ: {self.engine.map_def.name}")
        print()

        grid = self.engine.grid
        s = self.engine.state
        col_width = 8

        # ヘッダー行
        header = "  " + "".join(f" {str(c).center(col_width)}" for c in range(len(grid[0])))
        print(DIM(header))

        for r, row in enumerate(grid):
            cells = []
            for c, tile in enumerate(row):
                is_player = (s.px == c and s.py == r)
                icon = "🤖" if is_player else tile.icon
                label = tile.label
                cell_str = f"{icon}{label}".center(col_width)
                if is_player:
                    cells.append(CYAN(cell_str))
                else:
                    cells.append(cell_str)
            print(f"  {DIM(str(r))} " + " ".join(cells))

        print(DIM(self.SEPARATOR))

    def _print_stats(self) -> None:
        s = self.engine.state
        bar_len = 20
        filled = int(s.power / s.power_max * bar_len)
        bar = GREEN("█" * filled) + DIM("░" * (bar_len - filled))

        print(
            f"  鉱石:{YELLOW(str(s.ore).rjust(3))}  "
            f"製品:{YELLOW(str(s.product).rjust(3))}  "
            f"出荷:{YELLOW(str(s.shipped).rjust(3))}  "
            f"時間:{str(s.time).rjust(3)}"
        )
        print(f"  電力: [{bar}] {s.power}/{s.power_max}")
        print(f"  スコア: {BOLD(f'{s.score:.4f}')}")

    def _print_result(self, result: ExecutionResult) -> None:
        print()
        for msg, level in result.logs:
            if level == "ok":
                print(f"  {GREEN(msg)}")
            elif level == "error":
                print(f"  {RED(msg)}")
            elif level == "print":
                print(f"  {DIM('[print]')} {msg}")
            else:
                print(f"  {msg}")

    def _print_help(self) -> None:
        print(textwrap.dedent(f"""
        {BOLD('=== API ===')}
          move(dx, dy)   プレイヤーを移動  電力-{2}
          mine()         採掘場で採掘      電力-5, 鉱石+3
          craft()        工場で製造        電力-10, 鉱石-2, 製品+1
          shipping()     出荷場で出荷      電力-3
          status()       現在状態を dict で返す

        {BOLD('=== UIコマンド ===')}
          run            複数行コードを入力して実行
          reset          ゲームをリセット
          map <name>     マップ切り替え ({', '.join(ALL_MAPS)})
          history        過去の状態履歴
          help           このヘルプ
          quit / q       終了

        {BOLD('=== スコア式 ===')}
          出荷量 ÷ (消費電力 × 時間) × 1000

        {BOLD('=== コード例 ===')}
          move(1, 0)
          mine()
          craft()
          move(-1, 0)
          shipping()

          # status() で条件分岐も可能
          s = status()
          if s['ore'] >= 2:
              craft()
        """))

    def _print_history(self) -> None:
        if not self.engine.history:
            print(DIM("  履歴はありません"))
            return
        print(f"\n  {BOLD('履歴')} ({len(self.engine.history)} ターン)")
        for i, snap in enumerate(self.engine.history, 1):
            print(
                f"  Day{i:>3}: "
                f"鉱石={snap.ore} 製品={snap.product} "
                f"出荷={snap.shipped} 電力={snap.power} "
                f"スコア={snap.score:.4f}"
            )

    # ----------------------------------------------------------
    # 複数行コード入力
    # ----------------------------------------------------------

    def _collect_code(self) -> str:
        print(DIM("  コードを入力（空行2連続で実行、Ctrl+C でキャンセル）:"))
        lines: list[str] = []
        blank_count = 0
        try:
            while True:
                line = input("  ... ")
                if line == "":
                    blank_count += 1
                    if blank_count >= 2:
                        break
                else:
                    blank_count = 0
                lines.append(line)
        except KeyboardInterrupt:
            print(DIM("\n  キャンセル"))
            return ""
        return "\n".join(lines).rstrip()

    def _change_map(self, name: str) -> None:
        if name not in ALL_MAPS:
            print(RED(f"マップ '{name}' は存在しません: {list(ALL_MAPS)}"))
            return
        self.engine.change_map(ALL_MAPS[name])
        print(GREEN(f"マップを '{name}' に変更しました"))
