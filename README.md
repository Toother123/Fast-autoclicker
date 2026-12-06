# FastClicker

Bog standard auto clicker allowing you to add key binds from keyboard to mouse clicks.

Made by Toothbrush.

## Features

- Adjustable clicks per second (1 to 50,000, type an exact number or use the slider)
- Left or right click
- Bind any keyboard key, middle mouse or side mouse buttons to start/stop
- Toggle mode (press to start, press again to stop) or Hold mode (clicks while held)
- Single small `.exe`, no install needed

## Download

1. Open the **Actions** tab of this repo.
2. Click the latest green **Build FastClicker** run.
3. Download the **FastClicker** artifact at the bottom and unzip it.
4. Run `FastClicker.exe`.

Windows may show a SmartScreen warning because the app is unsigned. Click **More info**, then **Run anyway**.

## How to use

1. Drag the slider to set your CPS.
2. Choose Left or Right click.
3. Choose Toggle or Hold mode.
4. Click the **Keybind** button and press the key or mouse button you want (Esc cancels).
5. Press your keybind to start and stop clicking. Keep the window open while it runs.

Left and right click can't be used as the keybind.

## Notes

- Windows only.
- If clicks don't register in a program, run `FastClicker.exe` as administrator.
- Some games ban automation tools. Use at your own risk.

## Build it yourself

Pushing to this repo runs the GitHub Actions workflow in `.github/workflows/build.yml`, which builds the exe with PyInstaller. To build locally:

```
pip install pyinstaller
pyinstaller --onefile --noconsole --name FastClicker main.py
```
