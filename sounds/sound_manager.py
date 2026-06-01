import os
from typing import Optional
try:
    import pygame
except ImportError:
    pygame = None


class SoundManager:
    """Simple sound manager that loads expected filenames and exposes play controls.

    Filenames expected (relative to project root):
      sounds/slice.wav
      sounds/bomb.wav
      sounds/gameover.wav
      sounds/combo.wav
      sounds/background.wav  # optional background ambience

    If files are missing the manager will keep placeholders and not crash.
    """

    AUDIO_EXTENSIONS = [".wav", ".mp3"]

    DEFAULT_FILES = {
        "background": os.path.join("sounds", "background"),
        "slice": os.path.join("sounds", "slice"),
        "bomb": os.path.join("sounds", "bomb"),
        "combo": os.path.join("sounds", "combo"),
        "powerup": os.path.join("sounds", "powerup"),
        "gameover": os.path.join("sounds", "gameover"),
    }

    def __init__(self, engine):
        self.engine = engine
        self.project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.sounds = {}
        self.background_channel = None
        self.volume = 0.7
        try:
            pygame.mixer.init()
        except Exception:
            pass
        self._load_files()

    def _resolve_path(self, rel):
        return os.path.join(self.project_root, rel)

    def _find_audio_file(self, base_path: str) -> Optional[str]:
        for ext in self.AUDIO_EXTENSIONS:
            candidate = self._resolve_path(base_path + ext)
            if os.path.isfile(candidate):
                return candidate
        return None

    def _load_files(self):
        for key, rel in self.DEFAULT_FILES.items():
            path = self._find_audio_file(rel)
            if path:
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(self.volume)
                    self.sounds[key] = snd
                except Exception:
                    self.sounds[key] = None
            else:
                self.sounds[key] = None

    def set_volume(self, v: float):
        self.volume = max(0.0, min(1.0, float(v)))
        for s in self.sounds.values():
            if s:
                try:
                    s.set_volume(self.volume)
                except Exception:
                    pass

    def play(self, key: str):
        if not getattr(self.engine, "sound_enabled", True):
            return
        snd = self.sounds.get(key)
        if snd:
            try:
                snd.play()
            except Exception:
                pass

    def play_background(self, loops=-1):
        if not getattr(self.engine, "sound_enabled", True):
            return
        self.volume = getattr(self.engine, "music_volume", self.volume)
        self.set_volume(self.volume)
        snd = self.sounds.get("background")
        if snd:
            try:
                channel = pygame.mixer.find_channel() or pygame.mixer.Channel(0)
                channel.play(snd, loops=loops)
                channel.set_volume(self.volume * 0.6)
                self.background_channel = channel
            except Exception:
                pass

    def stop_background(self):
        if self.background_channel:
            try:
                self.background_channel.stop()
            except Exception:
                pass

    def play_slice(self):
        self.play("slice")

    def play_bomb(self):
        self.play("bomb")

    def play_combo(self):
        self.play("combo")

    def play_powerup(self):
        self.play("powerup")

    def play_gameover(self):
        self.play("gameover")
