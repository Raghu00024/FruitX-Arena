import os
try:
    import pygame
except ImportError:
    pygame = None
from typing import Any, Dict, Optional, Tuple


class AssetManager:
    """
    AssetManager loads and caches game assets from the project using relative paths.

    Required asset layout:
      fruits/apple.png
      fruits/banana.png
      fruits/orange.png
      fruits/watermelon.png
      fruits/pineapple.png
      fruits/bomb.png
      sounds/slice.wav or sounds/slice.mp3
      sounds/bomb.wav or sounds/bomb.mp3
      sounds/gameover.wav or sounds/gameover.mp3
      sounds/combo.wav or sounds/combo.mp3
      assets/images/background.jpg
      assets/images/menu_background.jpg
      assets/icons/game_icon.png
      
      Optional files:
      sounds/background.wav or sounds/background.mp3
      sounds/powerup.wav or sounds/powerup.mp3

    If files are missing, the manager creates safe placeholder assets so the game never crashes.
    """

    FRUIT_IMAGE_FILES = {
        "Apple": os.path.join("fruits", "apple.png"),
        "Banana": os.path.join("fruits", "banana.png"),
        "Orange": os.path.join("fruits", "orange.png"),
        "Watermelon": os.path.join("fruits", "watermelon.png"),
        "Pineapple": os.path.join("fruits", "pineapple.png"),
        "Bomb": os.path.join("fruits", "bomb.png"),
    }

    AUDIO_EXTENSIONS = [".wav", ".mp3"]

    SOUND_FILES = {
        "slice": os.path.join("sounds", "slice"),
        "bomb": os.path.join("sounds", "bomb"),
        "gameover": os.path.join("sounds", "gameover"),
        "combo": os.path.join("sounds", "combo"),
        "background": os.path.join("sounds", "background"),
        "powerup": os.path.join("sounds", "powerup"),
    }

    BACKGROUND_FILES = {
        "gameplay": "assets/images/background.jpg",
        "menu": "assets/images/menu_background.jpg",
        "icon": "assets/icons/game_icon.png",
    }

    PLACEHOLDER_COLORS = {
        "Apple": (235, 50, 80),
        "Banana": (240, 220, 40),
        "Orange": (245, 140, 30),
        "Watermelon": (124, 225, 76),
        "Pineapple": (220, 180, 40),
        "Bomb": (50, 50, 50),
        "default": (100, 110, 130),
    }

    def __init__(self, engine):
        self.engine = engine
        self.project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.loaded_images: Dict[str, Any] = {}
        self.scaled_images: Dict[Tuple[str, Tuple[int, int]], Any] = {}
        self.loaded_sounds: Dict[str, Optional[Any]] = {}
        self.report = {"loaded": [], "missing": [], "fallbacks": []}

    def _resolve_path(self, relative_path: str) -> str:
        return os.path.join(self.project_root, relative_path)

    def _resolve_audio_path(self, base_path: str) -> Optional[str]:
        for ext in self.AUDIO_EXTENSIONS:
            candidate = self._resolve_path(base_path + ext)
            if os.path.isfile(candidate):
                return candidate
        return None

    def _safe_load_image(self, path: str, key: str) -> Any:
        if not os.path.isfile(path):
            self.report["missing"].append(key)
            return self._create_placeholder_surface(key)

        try:
            image = self.engine.pygame.image.load(path).convert_alpha()
            self.report["loaded"].append(key)
            return image
        except Exception as exc:
            print(f"Warning: Failed to load image '{path}': {exc}")
            self.report["missing"].append(key)
            return self._create_placeholder_surface(key)

    def _safe_load_sound(self, base_path: str, key: str) -> Optional[Any]:
        path = self._resolve_audio_path(base_path)
        if not path:
            self.report["missing"].append(key)
            return None

        try:
            sound = self.engine.pygame.mixer.Sound(path)
            self.report["loaded"].append(key)
            return sound
        except Exception as exc:
            print(f"Warning: Failed to load sound '{path}': {exc}")
            self.report["missing"].append(key)
            return None

    def _create_placeholder_surface(self, key: str, size: Tuple[int, int] = (96, 96)) -> Any:
        color = self.PLACEHOLDER_COLORS.get(key, self.PLACEHOLDER_COLORS["default"])
        surface = pygame.Surface(size, pygame.SRCALPHA)
        surface.fill((*color, 200))
        text = self.engine.font_small.render(key[:10], True, (255, 255, 255))
        surface.blit(text, (max(4, (size[0] - text.get_width()) // 2), max(4, (size[1] - text.get_height()) // 2)))
        self.report["fallbacks"].append(key)
        return surface

    def load_assets(self) -> None:
        """Load the fixed asset set once at startup and produce a terminal report."""
        for key, relative in self.FRUIT_IMAGE_FILES.items():
            path = self._resolve_path(relative)
            self.loaded_images[key] = self._safe_load_image(path, key)

        for sound_key, relative in self.SOUND_FILES.items():
            path = self._resolve_path(relative)
            self.loaded_sounds[sound_key] = self._safe_load_sound(path, sound_key)

        for kind, relative in self.BACKGROUND_FILES.items():
            path = self._resolve_path(relative)
            if kind == "icon":
                if os.path.isfile(path):
                    try:
                        self.loaded_images["icon"] = self.engine.pygame.image.load(path).convert_alpha()
                        self.report["loaded"].append("icon")
                    except Exception as exc:
                        print(f"Warning: Failed to load icon '{path}': {exc}")
                        self.report["missing"].append("icon")
                else:
                    self.report["missing"].append("icon")
            else:
                image_key = f"background_{kind}"
                self.loaded_images[image_key] = self._safe_load_image(path, image_key)

        self._print_report()

    def get_image(self, key: str, size: Tuple[int, int] = None) -> Any:
        if key not in self.loaded_images:
            image = self._create_placeholder_surface(key, size or (96, 96))
            self.loaded_images[key] = image
            return image

        image = self.loaded_images[key]
        if size is None:
            return image

        cache_key = (key, size)
        if cache_key in self.scaled_images:
            return self.scaled_images[cache_key]

        original_size = image.get_size()
        if original_size == size:
            self.scaled_images[cache_key] = image
            return image

        scale = min(size[0] / original_size[0], size[1] / original_size[1])
        new_size = (max(1, int(original_size[0] * scale)), max(1, int(original_size[1] * scale)))
        scaled_surface = pygame.transform.smoothscale(image, new_size)
        self.scaled_images[cache_key] = scaled_surface
        return scaled_surface

    def get_sound(self, key: str) -> Optional[Any]:
        return self.loaded_sounds.get(key)

    def get_game_background(self) -> Optional[Any]:
        return self.loaded_images.get("background_gameplay")

    def get_menu_background(self) -> Optional[Any]:
        return self.loaded_images.get("background_menu")

    def get_icon(self) -> Optional[Any]:
        return self.loaded_images.get("icon")

    def _print_report(self) -> None:
        print("\n=== Asset Loading Report ===")
        print("Loaded assets:")
        for name in sorted(set(self.report["loaded"])):
            print(f"  - {name}")
        print("Missing assets:")
        for name in sorted(set(self.report["missing"])):
            print(f"  - {name}")
        print("Fallback assets in use:")
        for name in sorted(set(self.report["fallbacks"])):
            print(f"  - {name}")
        print("============================\n")

    def play_sound(self, key: str) -> None:
        # Prefer the centralized SoundManager if present on engine
        if hasattr(self.engine, "sound_manager") and self.engine.sound_manager:
            try:
                sm = self.engine.sound_manager
                if key == "slice":
                    sm.play_slice()
                    return
                if key == "bomb":
                    sm.play_bomb()
                    return
                if key == "combo":
                    sm.play_combo()
                    return
                if key == "gameover":
                    sm.play_gameover()
                    return
                if key == "background":
                    sm.play_background()
                    return
            except Exception:
                pass

        sound = self.get_sound(key)
        if sound:
            try:
                sound.play()
            except Exception:
                pass
