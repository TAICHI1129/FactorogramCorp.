from game.engine import GameEngine
from ui.pygame_ui import PygameUI

def main():
    engine = GameEngine()
    ui = PygameUI(engine)
    ui.run()

if __name__ == "__main__":
    main()