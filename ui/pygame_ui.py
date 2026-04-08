import pygame

TILE_SIZE = 48
FPS = 60

class PygameUI:
    def __init__(self, engine):
        pygame.init()
        self.engine = engine

        self.screen = pygame.display.set_mode((1100, 720))
        pygame.display.set_caption("FactorogramCorp")

        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 22)

        # ===== コードエディタ =====
        self.code_lines = ["move()"]
        self.cursor_x = 0
        self.cursor_y = 0

        # ===== 設定 =====
        self.speed = 1.0

    # =========================
    # メインループ
    # =========================
    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000

            self.handle_input()
            self.update(dt)
            self.draw()

    # =========================
    # 入力処理
    # =========================
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:

                # 終了
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    exit()

                # 実行（Ctrl+Enter）
                if event.key == pygame.K_RETURN and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    code = "\n".join(self.code_lines)
                    self.engine.execute(code)
                    return

                # 改行
                if event.key == pygame.K_RETURN:
                    self.code_lines.insert(self.cursor_y + 1, "")
                    self.cursor_y += 1
                    self.cursor_x = 0
                    return

                # バックスペース
                if event.key == pygame.K_BACKSPACE:
                    if self.cursor_x > 0:
                        line = self.code_lines[self.cursor_y]
                        self.code_lines[self.cursor_y] = line[:self.cursor_x-1] + line[self.cursor_x:]
                        self.cursor_x -= 1
                    elif self.cursor_y > 0:
                        prev = self.code_lines[self.cursor_y - 1]
                        self.cursor_x = len(prev)
                        self.code_lines[self.cursor_y - 1] += self.code_lines[self.cursor_y]
                        del self.code_lines[self.cursor_y]
                        self.cursor_y -= 1
                    return

                # カーソル移動
                if event.key == pygame.K_LEFT:
                    if self.cursor_x > 0:
                        self.cursor_x -= 1
                elif event.key == pygame.K_RIGHT:
                    if self.cursor_x < len(self.code_lines[self.cursor_y]):
                        self.cursor_x += 1
                elif event.key == pygame.K_UP:
                    if self.cursor_y > 0:
                        self.cursor_y -= 1
                        self.cursor_x = min(self.cursor_x, len(self.code_lines[self.cursor_y]))
                elif event.key == pygame.K_DOWN:
                    if self.cursor_y < len(self.code_lines) - 1:
                        self.cursor_y += 1
                        self.cursor_x = min(self.cursor_x, len(self.code_lines[self.cursor_y]))

                # 速度変更
                if event.key == pygame.K_1:
                    self.speed = 1.0
                elif event.key == pygame.K_2:
                    self.speed = 2.0
                elif event.key == pygame.K_3:
                    self.speed = 5.0

                # 文字入力
                if event.unicode and event.key != pygame.K_RETURN:
                    line = self.code_lines[self.cursor_y]
                    self.code_lines[self.cursor_y] = (
                        line[:self.cursor_x] + event.unicode + line[self.cursor_x:]
                    )
                    self.cursor_x += 1

        # ===== マウス設置 =====
        if pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()

            if mx < 600:  # 左側だけ（エディタと分離）
                gx = mx // TILE_SIZE
                gy = my // TILE_SIZE

                try:
                    self.engine.place("factory", gx, gy)
                except:
                    pass

    # =========================
    # 更新
    # =========================
    def update(self, dt):
        self.engine.update(dt * self.speed)

    # =========================
    # 描画
    # =========================
    def draw(self):
        self.screen.fill((30, 30, 30))

        self.draw_grid()
        self.draw_player()
        self.draw_ui()
        self.draw_editor()
        self.draw_error()

        pygame.display.flip()

    # =========================
    # グリッド描画
    # =========================
    def draw_grid(self):
        grid = self.engine.grid

        for y, row in enumerate(grid):
            for x, tile in enumerate(row):
                px = x * TILE_SIZE
                py = y * TILE_SIZE

                color = (60, 60, 60)

                if tile is None:
                    color = (40, 40, 40)
                else:
                    name = getattr(tile, "name", "")

                    if name == "factory":
                        color = (0, 200, 100)
                    elif name == "ore":
                        color = (0, 120, 255)
                    elif name == "wall":
                        color = (100, 100, 100)

                pygame.draw.rect(self.screen, color, (px, py, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(self.screen, (20, 20, 20),
                                 (px, py, TILE_SIZE, TILE_SIZE), 1)

    # =========================
    # プレイヤー
    # =========================
    def draw_player(self):
        s = self.engine.state

        x = s.px * TILE_SIZE
        y = s.py * TILE_SIZE

        pygame.draw.rect(self.screen, (255, 255, 0),
                         (x, y, TILE_SIZE, TILE_SIZE))

    # =========================
    # UI表示
    # =========================
    def draw_ui(self):
        s = self.engine.state

        text = f"Ore:{s.ore} Power:{s.power} Product:{s.product} Score:{s.score:.2f} Speed:{self.speed}x"
        img = self.font.render(text, True, (255, 255, 255))

        self.screen.blit(img, (10, 10))

    # =========================
    # コードエディタ描画
    # =========================
    def draw_editor(self):
        x_offset = 620
        y_offset = 50

        # 背景
        pygame.draw.rect(self.screen, (20, 20, 20),
                         (600, 0, 500, 720))

        for i, line in enumerate(self.code_lines):
            img = self.font.render(line, True, (200, 200, 200))
            self.screen.blit(img, (x_offset, y_offset + i * 22))

        # カーソル
        cx = x_offset + self.cursor_x * 10
        cy = y_offset + self.cursor_y * 22

        pygame.draw.rect(self.screen, (255, 255, 255), (cx, cy, 2, 18))

        # タイトル
        title = self.font.render("CODE (Ctrl+Enter to run)", True, (180, 180, 180))
        self.screen.blit(title, (620, 20))

    # =========================
    # エラー表示
    # =========================
    def draw_error(self):
        err = self.engine.state.last_error

        if err:
            img = self.font.render(err, True, (255, 100, 100))
            self.screen.blit(img, (620, 680))