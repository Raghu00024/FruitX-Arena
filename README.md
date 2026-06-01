# FRUIT X ARENA ⚔️

**FRUIT X ARENA** is an advanced Python arcade game that combines webcam hand tracking, neon cyberpunk visuals, physics-based fruit slicing, blade customization, account progression, and Android-ready support.

## Features

- Real-time webcam hand tracking powered by OpenCV and MediaPipe
- Dynamic blade effects: Fire, Ice, Lightning, Neon, Shadow and more
- Fruit slicing simulation with combo score, bombs, particle splashes, and screen shake
- Local SQLite authentication system with signup, login, progress save, and achievements
- Multiple screens: Intro, Login, Dashboard, Shop, Leaderboard, Profile, Gameplay, Settings, Achievements, Game Over
- Blade shop, XP, coins, levels, and daily reward structure
- Android-ready structure using Kivy and Python-compatible APK packaging support
- Modular architecture with separate engine, UI, webcam, auth, and effects packages

## Requirements

- Python 3.10+ (Python 3.11 or 3.12 recommended for full `pygame` compatibility)
- Windows PC or laptop
- Webcam
- Optional Android build environment for APK export

## Installation

1. Open a terminal inside the project folder.
2. Create a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

## Run the game

```powershell
python fruit_x_arena.py
```

### Headless test mode

```powershell
python fruit_x_arena.py --test
```

This starts the launcher in initialization-only mode and validates the game engine without opening the GUI.

## Android support

This project includes a Kivy-ready structure for Android packaging.
To package for Android, install `buildozer` or `p4a` in an Android-capable environment and use the `mobile_app.py` entrypoint.

## Project structure

- `fruit_x_arena.py` - main game launcher
- `auth/` - SQLite authentication and profile storage
- `engine/` - game engine, blades, fruit physics, leaderboards
- `ui/` - screen definitions and UI helpers
- `webcam/` - MediaPipe hand tracking and camera integration
- `effects/` - particle systems and visual effects
- `database/` - local game database storage
- `assets/` - placeholder image and icon directories
- `sounds/` - placeholder audio directories
- `fruit_x_arena.spec` - PyInstaller build specification
- `buildozer.spec` - Android APK packaging configuration
- `PACKAGING.md` - package build instructions
- `assets/icons/icon.png` - default application icon
- `assets/images/splash.png` - default mobile splash image
- `generate_assets.py` - helper script to regenerate placeholder icon and splash assets

## Packaging

### Windows

Use `pyinstaller fruit_x_arena.spec` to create a bundled executable. Copy `assets/` and `sounds/` into the output folder if needed.

### Android

The project includes `buildozer.spec` and a Kivy entrypoint in `mobile_app.py` for APK build readiness.
See `PACKAGING.md` for details.

## Notes

- If webcam access fails, the game falls back to a simulated blade mode.
- Add custom art and sound assets into `assets/` and `sounds/` directories as needed.
- The local database file is stored at `database/game_data.db` and is created automatically.
