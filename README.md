# Tiramisu

A small Python game project built with `arcade`.

## Setup

1. Use Python 3.14 on Windows.

2. Install the package in editable mode:

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e .
```

3. If dependencies are missing, install them manually:

```bash
python -m pip install arcade
```

## Run

```bash
python -m tiramisu
```

## Project structure

- `pyproject.toml` - project metadata and dependencies
- `src/tiramisu/main.py` - application entry point
- `src/tiramisu/menu.py` - main menu with a `Start` button
- `src/tiramisu/game.py` - game loop placeholder
- `src/tiramisu/settings.py` - window and color settings

## Notes

- Click `Start` to enter the game screen.
- Press `ESC` to exit the game view.
- Close the window to quit the application.
