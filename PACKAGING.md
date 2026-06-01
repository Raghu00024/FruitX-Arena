# Packaging FRUIT X ARENA ⚔️

## Windows executable with PyInstaller

1. Install PyInstaller in your virtual environment:

   ```powershell
   pip install pyinstaller
   ```

2. Build the executable:

   ```powershell
   pyinstaller fruit_x_arena.spec
   ```

3. The bundled executable will appear in `dist/Fruit_X_Arena/`.

4. Copy any additional asset folders (`assets`, `sounds`, `database`) into the distribution if they are not automatically included.

## Android APK build with Buildozer

1. Install Buildozer and required Android SDK/NDK dependencies on a Linux environment or WSL.
2. Place the project in a folder and run:

   ```bash
   buildozer init
   buildozer android debug
   ```

3. If the application uses `mobile_app.py` as a launcher, update `buildozer.spec` to point to `mobile_app.py` where needed. For example, use `source.include_exts` and entrypoint settings.
4. Install the generated APK on the device with:

   ```bash
   buildozer android debug deploy run
   ```

## Notes

- `mediapipe` and `opencv-python` may require additional Android recipe support or custom builds to run on mobile.
- For Android, camera permissions are requested via the spec file.
- If packaging for iOS or modern cross-platform Python mobile targets, additional adjustments may be required.
