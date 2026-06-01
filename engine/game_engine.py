import os
try:
    import pygame
except ImportError:
    pygame = None
from engine.asset_manager import AssetManager
from engine.scene_manager import SceneManager
from engine.blades import BladeStore
from engine.fruit_manager import FruitManager
from engine.leaderboard import LeaderboardManager
from engine.powerup_system import PowerupManager
from effects.particle_system import ParticleManager
from sounds.sound_manager import SoundManager


class FruitXEngine:
    def __init__(self, database, headless: bool = False):
        self.headless = headless
        self.width = 1280
        self.height = 720
        self.screen = None
        self.clock = None
        self.running = True
        self.database = database
        self.scene_manager = None
        self.hand_tracker = None
        self.blade_store = BladeStore()
        self.fruit_manager = FruitManager(self)
        self.particles = ParticleManager()
        self.leaderboard = LeaderboardManager(self.database)
        self.powerups = PowerupManager()
        self.sound_manager = None
        self.user_profile = None
        self.sound_enabled = True
        self.music_volume = 0.7
        self.fullscreen = False
        self.webcam_enabled = True
        self.pygame = None

        if not self.headless:
            try:
                import pygame
                self.pygame = pygame
            except ImportError as exc:
                print("Warning: pygame is unavailable. Running in headless mode instead.")
                self.headless = True

        if not self.headless:
            try:
                from webcam.hand_tracker import HandTracker
            except Exception as exc:
                HandTracker = None
                print(f"Warning: HandTracker unavailable: {exc}")

            from ui.screens.screen_manager import (
                IntroScreen,
                LoginScreen,
                SignupScreen,
                DashboardScreen,
                MainMenuScreen,
            )

            self.pygame.init()
            self._initialize_audio()
            self._load_fonts()
            os.environ["SDL_VIDEO_CENTERED"] = "1"
            self.screen = self.pygame.display.set_mode((self.width, self.height), self.pygame.RESIZABLE)
            self.assets = AssetManager(self)
            self.assets.load_assets()
            self.sound_manager = SoundManager(self)
            try:
                self.sound_manager.play_background()
            except Exception:
                pass
            icon = self.assets.get_icon()
            if icon:
                try:
                    self.pygame.display.set_icon(icon)
                except Exception:
                    pass
            self.pygame.display.set_caption("FRUIT X ARENA ⚔️")
            self.clock = self.pygame.time.Clock()
            self.scene_manager = SceneManager(self)
            self.hand_tracker = HandTracker() if HandTracker else None
            last_user = self.database.get_last_logged_in_profile()
            if last_user:
                self.user_profile = last_user
                self.scene_manager.go_to(MainMenuScreen(self))
            else:
                self.scene_manager.go_to(IntroScreen(self))
        else:
            self.clock = None

    def _load_fonts(self):
        import pygame

        pygame.font.init()
        self.font_large = pygame.font.SysFont("Segoe UI", 56, bold=True)
        self.font_medium = pygame.font.SysFont("Segoe UI", 30)
        self.font_small = pygame.font.SysFont("Segoe UI", 20)
        self.font_xsmall = pygame.font.SysFont("Segoe UI", 16)

    def _initialize_audio(self):
        try:
            self.pygame.mixer.init()
        except Exception:
            # Audio will remain optional; missing sound assets should not crash the game.
            pass

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = self.pygame.display.set_mode((self.width, self.height), self.pygame.FULLSCREEN)
        else:
            self.screen = self.pygame.display.set_mode((self.width, self.height), self.pygame.RESIZABLE)

    def run(self):
        if self.headless:
            print("FRUIT X ARENA [Game Engine] - headless test mode initialized successfully.")
            print(f"Window size: {self.width}x{self.height}")
            print("Game engine resources are ready.")
            return

        while self.running:
            dt = self.clock.tick(60) / 1000.0
            for event in self.pygame.event.get():
                if event.type == self.pygame.QUIT:
                    self.running = False
                elif event.type == self.pygame.VIDEORESIZE:
                    self.width, self.height = event.w, event.h
                    self.screen = self.pygame.display.set_mode((self.width, self.height), self.pygame.RESIZABLE)
                self.scene_manager.handle_event(event)

            self.scene_manager.update(dt)
            self.screen.fill((10, 10, 24))
            self.scene_manager.draw(self.screen)
            self.pygame.display.flip()

        if self.hand_tracker:
            self.hand_tracker.release()
        self.pygame.quit()
