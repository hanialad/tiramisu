import arcade

from .game import GameView
from .settings import MENU_BACKGROUND, MENU_STRIPE_COLOR, MENU_STRIPE_ALT_COLOR, MENU_FRAME_COLOR, MENU_BUTTON_COLOR, MENU_BUTTON_HOVER_COLOR, TEXT_COLOR, WINDOW_HEIGHT, WINDOW_WIDTH


class Button:
    def __init__(self, center_x, center_y, width, height, text, callback):
        self.center_x = center_x
        self.center_y = center_y
        self.width = width
        self.height = height
        self.text = text
        self.callback = callback
        self.hovered = False

    def draw(self):
        color = MENU_BUTTON_HOVER_COLOR if self.hovered else MENU_BUTTON_COLOR
        arcade.draw_lrbt_rectangle_filled(
            self.center_x - self.width / 2,
            self.center_x + self.width / 2,
            self.center_y - self.height / 2,
            self.center_y + self.height / 2,
            color,
        )
        arcade.draw_text(
            self.text,
            self.center_x,
            self.center_y,
            TEXT_COLOR,
            font_size=28,
            anchor_x="center",
            anchor_y="center",
        )

    def contains(self, x, y):
        left = self.center_x - self.width / 2
        right = self.center_x + self.width / 2
        bottom = self.center_y - self.height / 2
        top = self.center_y + self.height / 2
        return left <= x <= right and bottom <= y <= top

    def update_hover(self, x, y):
        self.hovered = self.contains(x, y)

    def on_click(self):
        self.callback()


class MainMenuView(arcade.View):
    def __init__(self):
        super().__init__()
        button_width, button_height = 220, 70
        self.start_button = Button(
            center_x=WINDOW_WIDTH / 2,
            center_y=WINDOW_HEIGHT / 2,
            width=button_width,
            height=button_height,
            text="Start",
            callback=self.start_game,
        )

    def on_show(self):
        arcade.set_background_color(MENU_BACKGROUND)

    def on_draw(self):
        self.clear()
        stripe_width = WINDOW_WIDTH / 20
        for index in range(20):
            stripe_color = MENU_STRIPE_COLOR if index % 2 == 0 else MENU_STRIPE_ALT_COLOR
            arcade.draw_lrbt_rectangle_filled(
                index * stripe_width,
                (index + 1) * stripe_width,
                0,
                WINDOW_HEIGHT,
                stripe_color,
            )

        frame_margin = 30
        arcade.draw_lrbt_rectangle_outline(
            frame_margin,
            WINDOW_WIDTH - frame_margin,
            frame_margin,
            WINDOW_HEIGHT - frame_margin,
            MENU_FRAME_COLOR,
            10,
        )

        title_x = WINDOW_WIDTH / 2
        title_y = WINDOW_HEIGHT * 0.75
        arcade.draw_text(
            "Tiramisu",
            title_x + 4,
            title_y - 4,
            (0, 0, 0, 90),
            font_size=82,
            font_name="Chunky Puffly",
            anchor_x="center",
            anchor_y="center",
        )
        arcade.draw_text(
            "Tiramisu",
            title_x,
            title_y,
            (255, 255, 255),
            font_size=82,
            font_name="Chunky Puffly",
            anchor_x="center",
            anchor_y="center",
        )
        self.start_button.draw()

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float):
        self.start_button.update_hover(x, y)

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        if button == arcade.MOUSE_BUTTON_LEFT and self.start_button.contains(x, y):
            self.start_button.on_click()

    def start_game(self):
        game_view = GameView()
        self.window.show_view(game_view)
