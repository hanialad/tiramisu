import arcade

from .menu import MainMenuView
from .settings import TITLE, WINDOW_HEIGHT, WINDOW_WIDTH


def main() -> None:
    window = arcade.Window(WINDOW_WIDTH, WINDOW_HEIGHT, TITLE)
    menu_view = MainMenuView()
    window.show_view(menu_view)
    arcade.run()


if __name__ == "__main__":
    main()
