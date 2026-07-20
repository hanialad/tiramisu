import arcade
import math

from .settings import CHARACTER_COLOR, CHARACTER_SPEED, GRAVITY, GRASS_COLOR, JUMP_SPEED, SKY_COLOR, TEXT_COLOR, WINDOW_HEIGHT, WINDOW_WIDTH


class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        self.ground_y = WINDOW_HEIGHT * 0.25
        self.character_x = WINDOW_WIDTH * 0.2
        self.character_y = self.ground_y
        self.vertical_velocity = 0.0
        self.move_left = False
        self.move_right = False
        self.animation_timer = 0.0
        self.on_ground = True

    def on_show(self):
        arcade.set_background_color(SKY_COLOR)

    def on_draw(self):
        self.clear()
        arcade.draw_lrbt_rectangle_filled(
            0,
            WINDOW_WIDTH,
            self.ground_y,
            WINDOW_HEIGHT,
            SKY_COLOR,
        )
        arcade.draw_lrbt_rectangle_filled(
            0,
            WINDOW_WIDTH,
            0,
            self.ground_y,
            GRASS_COLOR,
        )
        self.draw_cloud(180, 470, 60)
        self.draw_cloud(480, 520, 55)
        self.draw_cloud(660, 430, 50)
        self.draw_character(self.character_x, self.character_y, self.animation_timer)
        arcade.draw_text(
            "Game started! Press ESC to quit.",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT * 0.55,
            TEXT_COLOR,
            font_size=28,
            anchor_x="center",
            anchor_y="center",
        )

    def on_update(self, delta_time: float):
        if self.move_left:
            self.character_x -= CHARACTER_SPEED * delta_time
        if self.move_right:
            self.character_x += CHARACTER_SPEED * delta_time

        if self.move_left or self.move_right:
            self.animation_timer += delta_time * 10
        else:
            self.animation_timer = 0.0

        self.vertical_velocity -= GRAVITY * delta_time
        self.character_y += self.vertical_velocity * delta_time

        if self.character_y <= self.ground_y:
            self.character_y = self.ground_y
            self.vertical_velocity = 0.0
            self.on_ground = True
        else:
            self.on_ground = False

        self.character_x = max(20, min(WINDOW_WIDTH - 20, self.character_x))

    def on_key_press(self, key: int, modifiers: int):
        if key == arcade.key.LEFT:
            self.move_left = True
        elif key == arcade.key.RIGHT:
            self.move_right = True
        elif key == arcade.key.UP and self.on_ground:
            self.vertical_velocity = JUMP_SPEED
            self.on_ground = False
        elif key == arcade.key.ESCAPE:
            arcade.close_window()

    def on_key_release(self, key: int, modifiers: int):
        if key == arcade.key.LEFT:
            self.move_left = False
        elif key == arcade.key.RIGHT:
            self.move_right = False

    def draw_cloud(self, x: float, y: float, radius: float):
        arcade.draw_circle_filled(x - radius * 0.8, y, radius * 0.8, TEXT_COLOR)
        arcade.draw_circle_filled(x, y + radius * 0.2, radius, TEXT_COLOR)
        arcade.draw_circle_filled(x + radius * 0.8, y, radius * 0.8, TEXT_COLOR)

    def draw_character(self, center_x: float, ground_y: float, animation_timer: float):
        head_radius = 20
        torso_height = 50
        torso_width = 18
        leg_length = 40
        arm_length = 30
        walk_offset = math.sin(animation_timer) * 8 if animation_timer else 0

        arcade.draw_circle_filled(center_x, ground_y + torso_height + head_radius, head_radius, CHARACTER_COLOR)
        arcade.draw_lrbt_rectangle_filled(
            center_x - torso_width / 2,
            center_x + torso_width / 2,
            ground_y,
            ground_y + torso_height,
            CHARACTER_COLOR,
        )
        arcade.draw_line(center_x, ground_y, center_x - 12 - walk_offset, ground_y - leg_length, CHARACTER_COLOR, 6)
        arcade.draw_line(center_x, ground_y, center_x + 12 + walk_offset, ground_y - leg_length, CHARACTER_COLOR, 6)
        arcade.draw_line(center_x, ground_y + torso_height * 0.85, center_x - arm_length - walk_offset, ground_y + torso_height * 0.55, CHARACTER_COLOR, 6)
        arcade.draw_line(center_x, ground_y + torso_height * 0.85, center_x + arm_length + walk_offset, ground_y + torso_height * 0.55, CHARACTER_COLOR, 6)
