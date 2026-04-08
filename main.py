"""
Factorogram Corp. - メインエントリポイント
"""

from game.engine import GameEngine
from game.maps import DEFAULT_MAP
from ui.terminal import TerminalUI


def main():
    engine = GameEngine(map_def=DEFAULT_MAP)
    ui = TerminalUI(engine)
    ui.run()


if __name__ == "__main__":
    main()
