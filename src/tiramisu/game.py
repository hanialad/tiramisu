import arcade
import math
import random

from .settings import BUTTON_COLOR, BUTTON_HOVER_COLOR, CHARACTER_COLOR, CHARACTER_SPEED, GRAVITY, GRASS_COLOR, JUMP_SPEED, SKY_COLOR, TEXT_COLOR, WINDOW_HEIGHT, WINDOW_WIDTH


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
        self.world_width = WINDOW_WIDTH * 2.5
        self.camera_left = 0.0
        self.clouds = [
            (180, 470, 60, 0),
            (480, 520, 55, 1),
            (660, 430, 50, 2),
            (980, 500, 50, 3),
            (1280, 540, 55, 1),
            (1520, 460, 60, 2),
        ]
        self.hill_pattern = [
            (320, 80),
            (760, 120),
            (1220, 100),
            (1640, 90),
            (1980, 110),
        ]
        self.hill_segment_width = 1980
        self.min_obstacle_gap = 340
        self.max_obstacle_gap = 520
        self.obstacle_spawn_buffer = WINDOW_WIDTH * 2.2
        self.last_obstacle_x = WINDOW_WIDTH * 0.6
        self.obstacles = []
        self._populate_obstacles()
        self.close_button_hovered = False
        self.close_button_size = 50
        self.close_button_padding = 12
        half = self.close_button_size / 2
        self.close_button_x = WINDOW_WIDTH - half - self.close_button_padding
        self.close_button_y = WINDOW_HEIGHT - half - self.close_button_padding
        self.confirm_dialog_open = False
        self.confirm_exit_hovered = False
        self.confirm_return_hovered = False
        self.shadow_timer = 0.0

        self.dialog_width = 320
        self.dialog_height = 180
        self.dialog_x = WINDOW_WIDTH / 2
        self.dialog_y = WINDOW_HEIGHT / 2
        self.confirm_button_width = 120
        self.confirm_button_height = 50
        self.confirm_exit_x = self.dialog_x - 80
        self.confirm_return_x = self.dialog_x + 80
        self.confirm_exit_y = self.dialog_y - 40
        self.confirm_return_y = self.dialog_y - 40

        self.obstacles = []
        self.last_obstacle_x = WINDOW_WIDTH * 0.6
        self._populate_obstacles()
        self.last_obstacle_x = WINDOW_WIDTH * 0.6
        self._populate_obstacles()
        self.game_over = False
        self.try_again_hovered = False
        self.try_again_width = 180
        self.try_again_height = 60
        self.try_again_x = WINDOW_WIDTH / 2
        self.try_again_y = WINDOW_HEIGHT / 2 - 50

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

        for cloud_x, cloud_y, cloud_radius, cloud_type in self.clouds:
            self.draw_cloud(cloud_x - self.camera_left, cloud_y, cloud_radius, cloud_type)

        segment = int((self.camera_left - WINDOW_WIDTH) // self.hill_segment_width) - 1
        end_segment = int((self.camera_left + WINDOW_WIDTH) // self.hill_segment_width) + 2
        for segment_index in range(segment, end_segment):
            base_x = segment_index * self.hill_segment_width
            for offset_x, height in self.hill_pattern:
                self.draw_hill(base_x + offset_x - self.camera_left, self.ground_y, 180, height)

        for obstacle in self.obstacles:
            self.draw_obstacle(obstacle["type"], obstacle["x"] - self.camera_left, obstacle["y"], obstacle["width"], obstacle["height"])

        self.draw_character(self.character_x - self.camera_left, self.character_y, self.animation_timer)
        self.draw_close_button()
        if self.game_over:
            self.draw_game_over()
        if self.confirm_dialog_open:
            self.draw_confirmation_dialog()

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

        self.shadow_timer += delta_time

        if self.game_over:
            return

        self.character_x = max(20, self.character_x)
        self.camera_left = max(0, self.character_x - WINDOW_WIDTH * 0.5)

        self.obstacles = [
            obstacle
            for obstacle in self.obstacles
            if obstacle["x"] + obstacle["width"] / 2 > self.camera_left - 120
        ]
        self._populate_obstacles()

        if self._check_collision():
            self.game_over = True
            return

        cloud_speed = 20
        self.clouds = [
            (x + cloud_speed * delta_time, y, radius, cloud_type)
            for x, y, radius, cloud_type in self.clouds
        ]
        for index, (x, y, radius, cloud_type) in enumerate(self.clouds):
            if x - self.camera_left > WINDOW_WIDTH + radius * 2:
                self.clouds[index] = (self.camera_left - radius * 2, y, radius, cloud_type)

    def on_key_press(self, key: int, modifiers: int):
        if key == arcade.key.LEFT:
            self.move_left = True
        elif key == arcade.key.RIGHT:
            self.move_right = True
        elif key in (arcade.key.UP, arcade.key.W, arcade.key.SPACE) and self.on_ground:
            self.vertical_velocity = JUMP_SPEED
            self.on_ground = False
        elif key == arcade.key.ESCAPE:
            arcade.close_window()

    def on_key_release(self, key: int, modifiers: int):
        if key == arcade.key.LEFT:
            self.move_left = False
        elif key == arcade.key.RIGHT:
            self.move_right = False

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float):
        if self.confirm_dialog_open:
            self.confirm_exit_hovered = self._dialog_button_contains(x, y, self.confirm_exit_x, self.confirm_exit_y, self.confirm_button_width, self.confirm_button_height)
            self.confirm_return_hovered = self._dialog_button_contains(x, y, self.confirm_return_x, self.confirm_return_y, self.confirm_button_width, self.confirm_button_height)
        elif self.game_over:
            self.try_again_hovered = self._dialog_button_contains(x, y, self.try_again_x, self.try_again_y, self.try_again_width, self.try_again_height)
        else:
            self.close_button_hovered = self._close_button_contains(x, y)

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        if self.confirm_dialog_open:
            if self._dialog_button_contains(x, y, self.confirm_exit_x, self.confirm_exit_y, self.confirm_button_width, self.confirm_button_height):
                arcade.close_window()
            elif self._dialog_button_contains(x, y, self.confirm_return_x, self.confirm_return_y, self.confirm_button_width, self.confirm_button_height):
                self.confirm_dialog_open = False
        elif self.game_over:
            if self._dialog_button_contains(x, y, self.try_again_x, self.try_again_y, self.try_again_width, self.try_again_height):
                self.restart_game()
        elif self._close_button_contains(x, y):
            self.confirm_dialog_open = True

    def draw_close_button(self):
        color = (220, 55, 55) if self.close_button_hovered else (180, 40, 40)
        half = self.close_button_size / 2
        arcade.draw_lrbt_rectangle_filled(
            self.close_button_x - half,
            self.close_button_x + half,
            self.close_button_y - half,
            self.close_button_y + half,
            color,
        )
        arcade.draw_text(
            "X",
            self.close_button_x,
            self.close_button_y,
            (255, 255, 255),
            font_size=32,
            anchor_x="center",
            anchor_y="center",
        )

    def draw_mushroom(self, x: float, y: float, width: float, height: float):
        stem_width = width * 0.4
        stem_height = height * 0.5
        stem_left = x - stem_width / 2
        stem_right = x + stem_width / 2
        stem_top = y + stem_height
        shadow_offset = math.sin(self.shadow_timer * 2) * 2
        arcade.draw_ellipse_filled(x + shadow_offset, y - 6, width * 1.2, 12, (0, 0, 0, 60))
        arcade.draw_lrbt_rectangle_filled(
            stem_left,
            stem_right,
            y,
            stem_top,
            (245, 222, 179),
        )
        arcade.draw_ellipse_filled(
            x,
            stem_top + width * 0.15,
            width * 1.8,
            width * 0.85,
            (220, 20, 60),
        )
        arcade.draw_circle_filled(x - width * 0.35, stem_top + width * 0.1, width * 0.18, (255, 255, 255))
        arcade.draw_circle_filled(x + width * 0.2, stem_top + width * 0.18, width * 0.14, (255, 255, 255))
        arcade.draw_circle_filled(x + width * 0.45, stem_top + width * 0.05, width * 0.13, (255, 255, 255))

    def draw_rock(self, x: float, y: float, width: float, height: float):
        rock_center_y = y + height * 0.5
        shadow_offset = math.sin(self.shadow_timer * 2.2) * 2
        arcade.draw_ellipse_filled(x + shadow_offset, y - 6, width * 1.2, 10, (0, 0, 0, 60))
        arcade.draw_ellipse_filled(x, rock_center_y, width * 1.1, height, (120, 120, 120))
        arcade.draw_ellipse_filled(x - width * 0.2, rock_center_y - height * 0.2, width * 0.6, height * 0.4, (140, 140, 140))
        arcade.draw_ellipse_filled(x + width * 0.25, rock_center_y - height * 0.1, width * 0.5, height * 0.35, (160, 160, 160))
        arcade.draw_circle_filled(x - width * 0.25, rock_center_y - height * 0.05, width * 0.1, (180, 180, 180))
        arcade.draw_circle_filled(x + width * 0.3, rock_center_y - height * 0.15, width * 0.08, (170, 170, 170))

    def _make_mushroom(self):
        mushroom_x = random.uniform(WINDOW_WIDTH * 0.6, self.world_width - 80)
        return {"type": "mushroom", "x": mushroom_x, "y": self.ground_y, "width": 40, "height": 50}

    def draw_obstacle(self, obstacle_type: str, x: float, y: float, width: float, height: float):
        if obstacle_type == "mushroom":
            self.draw_mushroom(x, y, width, height)
        else:
            self.draw_rock(x, y, width, height)

    def draw_game_over(self):
        arcade.draw_lrbt_rectangle_filled(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, (0, 0, 0, 140))
        arcade.draw_text(
            "GAME OVER",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT * 0.65,
            (255, 255, 255),
            font_size=64,
            anchor_x="center",
            anchor_y="center",
        )
        button_color = BUTTON_HOVER_COLOR if self.try_again_hovered else BUTTON_COLOR
        half_w = self.try_again_width / 2
        half_h = self.try_again_height / 2
        arcade.draw_lrbt_rectangle_filled(
            self.try_again_x - half_w,
            self.try_again_x + half_w,
            self.try_again_y - half_h,
            self.try_again_y + half_h,
            button_color,
        )
        arcade.draw_text(
            "Try Again",
            self.try_again_x,
            self.try_again_y,
            TEXT_COLOR,
            font_size=24,
            anchor_x="center",
            anchor_y="center",
        )

    def restart_game(self):
        self.character_x = WINDOW_WIDTH * 0.2
        self.character_y = self.ground_y
        self.vertical_velocity = 0.0
        self.move_left = False
        self.move_right = False
        self.animation_timer = 0.0
        self.on_ground = True
        self.camera_left = 0.0
        self.game_over = False
        self.try_again_hovered = False
        self.obstacles = [self._make_obstacle()]
        self.draw_dialog_button(
            self.confirm_return_x,
            self.confirm_return_y,
            self.confirm_button_width,
            self.confirm_button_height,
            "Return",
            self.confirm_return_hovered,
        )

    def draw_dialog_button(self, center_x: float, center_y: float, width: float, height: float, text: str, hovered: bool):
        color = BUTTON_HOVER_COLOR if hovered else BUTTON_COLOR
        arcade.draw_lrbt_rectangle_filled(
            center_x - width / 2,
            center_x + width / 2,
            center_y - height / 2,
            center_y + height / 2,
            color,
        )
        arcade.draw_text(
            text,
            center_x,
            center_y,
            TEXT_COLOR,
            font_size=20,
            anchor_x="center",
            anchor_y="center",
        )

    def _dialog_button_contains(self, x: float, y: float, center_x: float, center_y: float, width: float, height: float) -> bool:
        half_w = width / 2
        half_h = height / 2
        return center_x - half_w <= x <= center_x + half_w and center_y - half_h <= y <= center_y + half_h

    def _check_collision(self) -> bool:
        character_left = self.character_x - 18
        character_right = self.character_x + 18
        character_bottom = self.character_y
        character_top = self.character_y + 70

        for obstacle in self.obstacles:
            obs_left = obstacle["x"] - obstacle["width"] / 2
            obs_right = obstacle["x"] + obstacle["width"] / 2
            obs_bottom = obstacle["y"]
            obs_top = obstacle["y"] + obstacle["height"]
            if (
                character_right >= obs_left
                and character_left <= obs_right
                and character_top >= obs_bottom
                and character_bottom <= obs_top
            ):
                return True
        return False

    def _populate_obstacles(self):
        target_x = self.character_x + self.obstacle_spawn_buffer
        next_x = self.last_obstacle_x
        while next_x < target_x:
            next_x += random.uniform(self.min_obstacle_gap, self.max_obstacle_gap)
            self.obstacles.append(self._make_obstacle(next_x))
        self.last_obstacle_x = next_x

    def _make_obstacle(self, x: float):
        obstacle_type = random.choice(["mushroom", "rock"])
        if obstacle_type == "mushroom":
            return {"type": obstacle_type, "x": x, "y": self.ground_y - 6, "width": 28, "height": 36}
        return {"type": obstacle_type, "x": x, "y": self.ground_y - 6, "width": 34, "height": 24}

    def _close_button_contains(self, x: float, y: float) -> bool:
        half = self.close_button_size / 2
        return (
            self.close_button_x - half <= x <= self.close_button_x + half
            and self.close_button_y - half <= y <= self.close_button_y + half
        )

    def draw_cloud(self, x: float, y: float, radius: float, cloud_type: int):
        base_color = (255, 255, 255, 230)
        if cloud_type == 0:
            arcade.draw_ellipse_filled(x, y, radius * 2.4, radius * 1.2, base_color)
            arcade.draw_circle_filled(x - radius * 0.7, y + radius * 0.1, radius * 0.85, base_color)
            arcade.draw_circle_filled(x + radius * 0.6, y + radius * 0.2, radius * 0.9, base_color)
        elif cloud_type == 1:
            arcade.draw_ellipse_filled(x, y, radius * 2.0, radius * 1.1, base_color)
            arcade.draw_circle_filled(x - radius * 0.9, y, radius * 0.75, base_color)
            arcade.draw_circle_filled(x + radius * 0.8, y - radius * 0.05, radius * 0.95, base_color)
            arcade.draw_circle_filled(x, y + radius * 0.3, radius * 0.65, base_color)
        elif cloud_type == 2:
            arcade.draw_circle_filled(x - radius * 0.8, y, radius * 0.75, base_color)
            arcade.draw_circle_filled(x, y + radius * 0.3, radius * 1.0, base_color)
            arcade.draw_circle_filled(x + radius * 0.9, y, radius * 0.7, base_color)
            arcade.draw_lbwh_rectangle_filled(
                x - radius * 0.6,
                y - radius * 0.2,
                radius * 1.25,
                radius * 0.8,
                base_color,
            )
        else:
            arcade.draw_ellipse_filled(x, y, radius * 2.2, radius * 1.0, base_color)
            arcade.draw_circle_filled(x - radius * 0.5, y + radius * 0.2, radius * 0.8, base_color)
            arcade.draw_circle_filled(x + radius * 0.3, y + radius * 0.4, radius * 0.85, base_color)
            arcade.draw_circle_filled(x + radius * 0.9, y - radius * 0.1, radius * 0.7, base_color)

    def draw_hill(self, center_x: float, ground_y: float, width: float, height: float):
        fill_color = (84, 150, 98)
        outline_color = (56, 102, 62)
        arcade.draw_ellipse_filled(center_x, ground_y + height * 0.5, width, height, fill_color)
        arcade.draw_ellipse_outline(center_x, ground_y + height * 0.5, width, height, outline_color, 5)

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
