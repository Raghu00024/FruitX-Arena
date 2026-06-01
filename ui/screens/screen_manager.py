import pygame
import random
import cv2
import math
import numpy as np
from engine.scene_manager import SceneBase
from engine.blades import BladeStore
from engine.powerup_system import PowerupType


class Button:
    def __init__(self, rect, label, action=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action

    def draw(self, surface, font, primary=True, mouse_pos=None):
        if mouse_pos is None:
            mouse_pos = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mouse_pos)
        base = (40, 220, 255) if primary else (80, 80, 120)
        hover = (120, 255, 220) if primary else (120, 120, 140)
        bg_color = hover if hovered else base
        border_color = (255, 255, 255) if hovered else (220, 220, 255)
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=16)
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=16)
        text = font.render(self.label, True, (10, 10, 28))
        surface.blit(text, (self.rect.centerx - text.get_width() / 2, self.rect.centery - text.get_height() / 2))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class InputBox:
    def __init__(self, rect, text="", label="", password=False):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.active = False
        self.label = label
        self.password = password

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                self.active = False
            elif len(self.text) < 24:
                self.text += event.unicode

    def draw(self, surface, font):
        # Draw label above the input box
        if self.label:
            label_text = font.render(self.label, True, (180, 220, 255))
            surface.blit(label_text, (self.rect.x, self.rect.y - 35))
        
        # Draw input box border and background
        color = (255, 255, 255) if self.active else (160, 160, 200)
        pygame.draw.rect(surface, (18, 18, 38), self.rect, border_radius=10)
        pygame.draw.rect(surface, color, self.rect, 2, border_radius=10)
        
        # Render text (masked if password field)
        display_text = self.text if not self.password else "*" * len(self.text)
        text_surf = font.render(display_text if display_text else "", True, color)
        surface.blit(text_surf, (self.rect.x + 12, self.rect.y + 12))


class IntroScreen(SceneBase):
    def start(self):
        self.title = self.engine.font_large.render("⚔️ FRUIT X ARENA ⚔️", True, (0, 255, 220))
        self.subtitle = self.engine.font_medium.render("Real Hand. Real Blade. Real Action.", True, (180, 255, 255))
        self.play_button = Button((self.engine.width // 2 - 140, self.engine.height // 2 + 80, 280, 60), "Enter Arena")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.play_button.is_clicked(event.pos):
            self.engine.scene_manager.go_to(LoginScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        surface.blit(self.title, (self.engine.width // 2 - self.title.get_width() / 2, self.engine.height * 0.2))
        surface.blit(self.subtitle, (self.engine.width // 2 - self.subtitle.get_width() / 2, self.engine.height * 0.35))
        self.play_button.draw(surface, self.engine.font_medium)


class LoginScreen(SceneBase):
    def start(self):
        self.username_input = InputBox((self.engine.width // 2 - 180, self.engine.height // 2 - 40, 360, 50), label="Username", password=False)
        self.password_input = InputBox((self.engine.width // 2 - 180, self.engine.height // 2 + 60, 360, 50), label="Password", password=True)
        self.login_button = Button((self.engine.width // 2 - 140, self.engine.height // 2 + 150, 280, 55), "Login")
        self.signup_button = Button((self.engine.width // 2 - 140, self.engine.height // 2 + 220, 280, 50), "Create Account", action="signup")
        self.message = ""

    def handle_event(self, event):
        self.username_input.handle_event(event)
        self.password_input.handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.login_button.is_clicked(event.pos):
                username = self.username_input.text.strip()
                password = self.password_input.text.strip()
                print(f"[DEBUG] Login attempt: username='{username}', password_len={len(password)}")
                profile = self.engine.database.login(username, password)
                if profile:
                    self.engine.user_profile = profile
                    self.message = "Welcome back, " + username
                    print(f"[DEBUG] Login successful for user: {username}")
                    self.engine.scene_manager.go_to(MainMenuScreen(self.engine))
                else:
                    self.message = "Invalid credentials. Try again."
                    print(f"[DEBUG] Login failed for user: {username}")
            if self.signup_button.is_clicked(event.pos):
                self.engine.scene_manager.go_to(SignupScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("LOGIN", True, (0, 255, 220))
        surface.blit(title, (self.engine.width // 2 - title.get_width() / 2, 80))
        self.username_input.draw(surface, self.engine.font_medium)
        self.password_input.draw(surface, self.engine.font_medium)
        self.login_button.draw(surface, self.engine.font_medium)
        self.signup_button.draw(surface, self.engine.font_small, primary=False)
        message = self.engine.font_small.render(self.message, True, (255, 140, 140))
        surface.blit(message, (self.engine.width // 2 - message.get_width() / 2, self.engine.height // 2 + 300))


class SignupScreen(SceneBase):
    def start(self):
        self.username_input = InputBox((self.engine.width // 2 - 180, self.engine.height // 2 - 40, 360, 50), label="Username", password=False)
        self.password_input = InputBox((self.engine.width // 2 - 180, self.engine.height // 2 + 60, 360, 50), label="Password", password=True)
        self.signup_button = Button((self.engine.width // 2 - 140, self.engine.height // 2 + 150, 280, 55), "Signup")
        self.back_button = Button((self.engine.width // 2 - 140, self.engine.height // 2 + 220, 280, 50), "Back to Login", action="back")
        self.message = "Create a new account"

    def handle_event(self, event):
        self.username_input.handle_event(event)
        self.password_input.handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.signup_button.is_clicked(event.pos):
                username = self.username_input.text.strip()
                password = self.password_input.text.strip()
                print(f"[DEBUG] Signup attempt: username='{username}', password_len={len(password)}")
                if username and password:
                    success = self.engine.database.signup(username, password)
                    if success:
                        self.message = "Account created. Login now."
                        print(f"[DEBUG] Signup successful for user: {username}")
                        self.engine.scene_manager.go_to(LoginScreen(self.engine))
                    else:
                        self.message = "Username already exists."
                        print(f"[DEBUG] Signup failed: username already exists")
                else:
                    self.message = "Enter username and password."
                    print(f"[DEBUG] Signup failed: empty fields")
            if self.back_button.is_clicked(event.pos):
                self.engine.scene_manager.go_to(LoginScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("SIGNUP", True, (255, 190, 20))
        surface.blit(title, (self.engine.width // 2 - title.get_width() / 2, 80))
        self.username_input.draw(surface, self.engine.font_medium)
        self.password_input.draw(surface, self.engine.font_medium)
        self.signup_button.draw(surface, self.engine.font_medium)
        self.back_button.draw(surface, self.engine.font_small, primary=False)
        message = self.engine.font_small.render(self.message, True, (180, 220, 255))
        surface.blit(message, (self.engine.width // 2 - message.get_width() / 2, self.engine.height // 2 + 300))


class MainMenuScreen(SceneBase):
    def start(self):
        self.title_offset = 0.0
        gap = 70
        x = self.engine.width // 2 - 220
        y = 220
        labels = [
            "Play Game",
            "Dashboard",
            "Leaderboard",
            "Profile",
            "Settings",
            "About Us",
            "Help",
            "Updates",
            "Exit",
        ]
        self.buttons = [
            Button((x, y + idx * gap, 440, 60), label) for idx, label in enumerate(labels)
        ]
        self.description = "A modern hand-tracking fruit slicing experience."

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button in self.buttons:
                if button.is_clicked(event.pos):
                    if button.label == "Play Game":
                        from engine.modern_gameplay import ModernGameplayScreen
                        self.engine.scene_manager.go_to(ModernGameplayScreen(self.engine))
                    elif button.label == "Dashboard":
                        self.engine.scene_manager.go_to(DashboardScreen(self.engine))
                    elif button.label == "Leaderboard":
                        self.engine.scene_manager.go_to(LeaderboardScreen(self.engine))
                    elif button.label == "Profile":
                        self.engine.scene_manager.go_to(ProfileScreen(self.engine))
                    elif button.label == "Settings":
                        self.engine.scene_manager.go_to(SettingsScreen(self.engine))
                    elif button.label == "About Us":
                        self.engine.scene_manager.go_to(AboutUsScreen(self.engine))
                    elif button.label == "Help":
                        self.engine.scene_manager.go_to(HelpScreen(self.engine))
                    elif button.label == "Updates":
                        self.engine.scene_manager.go_to(UpdatesScreen(self.engine))
                    elif button.label == "Exit":
                        if hasattr(self.engine, "pygame"):
                            self.engine.running = False
                    return

    def update(self, dt):
        self.title_offset = (self.title_offset + dt * 30) % 360

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("FRUIT X ARENA", True, (0, 255, 210))
        surface.blit(title, (self.engine.width // 2 - title.get_width() // 2, 80))
        subtitle = self.engine.font_medium.render(self.description, True, (200, 220, 255))
        surface.blit(subtitle, (self.engine.width // 2 - subtitle.get_width() // 2, 160))
        accent_y = int(190 + (1 + math.sin(pygame.time.get_ticks() * 0.002)) * 4)
        pygame.draw.line(surface, (0, 255, 190), (self.engine.width // 2 - 260, accent_y), (self.engine.width // 2 + 260, accent_y), 3)
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.draw(surface, self.engine.font_medium, mouse_pos=mouse_pos)
        note = self.engine.font_small.render("Use the menu to access game features and settings.", True, (170, 200, 220))
        surface.blit(note, (self.engine.width // 2 - note.get_width() // 2, self.engine.height - 70))


class DashboardScreen(SceneBase):
    def start(self):
        self.buttons = [
            Button((80, 520, 240, 60), "Play"),
            Button((350, 520, 240, 60), "Blade Shop"),
            Button((620, 520, 240, 60), "Leaderboard"),
            Button((890, 520, 240, 60), "Achievements"),
        ]
        self.logout_button = Button((80, 600, 240, 60), "Logout", primary=False)
        self.player_stats = self.engine.leaderboard.get_player_summary(self.engine.user_profile)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button in self.buttons:
                if button.is_clicked(event.pos):
                    if button.label == "Play":
                        from engine.modern_gameplay import ModernGameplayScreen
                        self.engine.scene_manager.go_to(ModernGameplayScreen(self.engine))
                    elif button.label == "Blade Shop":
                        self.engine.scene_manager.go_to(ShopScreen(self.engine))
                    elif button.label == "Leaderboard":
                        self.engine.scene_manager.go_to(LeaderboardScreen(self.engine))
                    elif button.label == "Achievements":
                        self.engine.scene_manager.go_to(AchievementsScreen(self.engine))
                    return
            if self.logout_button.is_clicked(event.pos):
                self.engine.database.clear_last_login()
                self.engine.user_profile = None
                self.engine.scene_manager.go_to(LoginScreen(self.engine))

    def update(self, dt):
        self.player_stats = self.engine.leaderboard.get_player_summary(self.engine.user_profile)

    def draw(self, surface):
        self.draw_menu_background(surface)
        self.player_stats = self.player_stats or self.engine.leaderboard.get_player_summary(self.engine.user_profile)
        header = self.engine.font_large.render(f"WELCOME, {self.engine.user_profile.username}", True, (0, 255, 210))
        surface.blit(header, (80, 80))
        info = self.engine.font_medium.render(f"Coins: {self.engine.user_profile.coins}   XP: {self.engine.user_profile.xp}   Level: {self.engine.user_profile.level}", True, (220, 220, 255))
        surface.blit(info, (80, 170))

        summary_lines = [
            f"Current Score: {self.player_stats['current_score']}",
            f"Best Score: {self.player_stats['best_score']}",
            f"Current Rank: #{self.player_stats['rank']}",
            f"Total Games Played: {self.player_stats['games_played']}",
            f"Last Played: {self.player_stats['last_played'] or 'Never'}",
            f"Leaderboard Position: #{self.player_stats['leaderboard_position']}",
        ]

        y = 230
        for line in summary_lines:
            text = self.engine.font_medium.render(line, True, (220, 220, 255))
            surface.blit(text, (80, y))
            y += 44

        selected = self.engine.font_medium.render(f"Selected Blade: {self.engine.user_profile.selected_blade}", True, (220, 220, 255))
        surface.blit(selected, (80, y + 10))

        for button in self.buttons:
            button.draw(surface, self.engine.font_medium)
        self.logout_button.draw(surface, self.engine.font_medium)
        daily = self.engine.font_small.render("Daily rewards and missions update every session.", True, (160, 200, 255))
        surface.blit(daily, (80, 500))


class ShopScreen(SceneBase):
    def start(self):
        self.blade_store = BladeStore()
        self.buttons = []
        self.popup = None
        self.message = ""
        self.refresh_items()

    def refresh_items(self):
        self.buttons.clear()
        x, y = 80, 180
        for blade in self.blade_store.list_blades():
            rect = (x, y, 320, 90)
            self.buttons.append((blade, pygame.Rect(rect)))
            y += 110
            if y > self.engine.height - 140:
                y = 180
                x += 380

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos
            for blade, rect in self.buttons:
                if rect.collidepoint(pos):
                    if blade.name in self.engine.user_profile.blade_inventory:
                        self.message = f"{blade.name} already unlocked."
                    elif self.engine.user_profile.coins >= blade.cost:
                        self.engine.user_profile.coins -= blade.cost
                        self.engine.user_profile.unlock_blade(blade.name)
                        self.message = f"Unlocked {blade.name}!"
                    else:
                        self.message = "Not enough coins."
            if pygame.Rect(80, self.engine.height - 100, 240, 55).collidepoint(pos):
                self.engine.scene_manager.go_to(DashboardScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("BLADE SHOP", True, (255, 170, 50))
        surface.blit(title, (80, 80))
        info = self.engine.font_small.render("Select and unlock futuristic blade skins.", True, (180, 220, 255))
        surface.blit(info, (80, 150))
        for blade, rect in self.buttons:
            color = (22, 34, 74)
            pygame.draw.rect(surface, color, rect, border_radius=14)
            name_text = self.engine.font_medium.render(blade.name, True, blade.color)
            surface.blit(name_text, (rect.x + 18, rect.y + 12))
            detail = self.engine.font_small.render(blade.description, True, (220, 220, 220))
            surface.blit(detail, (rect.x + 18, rect.y + 48))
            cost = "Owned" if blade.name in self.engine.user_profile.blade_inventory else f"{blade.cost} Coins"
            cost_text = self.engine.font_small.render(cost, True, (255, 255, 170))
            surface.blit(cost_text, (rect.x + rect.width - cost_text.get_width() - 16, rect.y + 14))
        back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Dashboard")
        back_button.draw(surface, self.engine.font_medium)
        if self.message:
            msg = self.engine.font_small.render(self.message, True, (200, 255, 180))
            surface.blit(msg, (420, self.engine.height - 90))


class LeaderboardScreen(SceneBase):
    def start(self):
        self.records = self.engine.leaderboard.get_top_scores()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if pygame.Rect(80, self.engine.height - 100, 240, 55).collidepoint(event.pos):
                self.engine.scene_manager.go_to(DashboardScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("LEADERBOARD", True, (120, 240, 255))
        surface.blit(title, (80, 80))
        y = 180
        for record in self.records:
            text = self.engine.font_medium.render(
                f"#{record['rank']}  {record['username']}  -  Score: {record['score']}  Coins: {record['coins']}  Streak: {record['streak']}", True, (220, 220, 255)
            )
            surface.blit(text, (80, y))
            y += 52
        back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Dashboard")
        back_button.draw(surface, self.engine.font_medium)


class ProfileScreen(SceneBase):
    def start(self):
        self.stats = self.engine.leaderboard.get_player_history(self.engine.user_profile)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if pygame.Rect(80, self.engine.height - 100, 240, 55).collidepoint(event.pos):
                self.engine.scene_manager.go_to(DashboardScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("PROFILE", True, (150, 210, 255))
        surface.blit(title, (80, 80))
        labels = [
            f"Username: {self.engine.user_profile.username}",
            f"Level: {self.engine.user_profile.level}",
            f"Coins: {self.engine.user_profile.coins}",
            f"XP: {self.engine.user_profile.xp}",
            f"High Score: {self.engine.user_profile.high_score}",
            f"Selected Blade: {self.engine.user_profile.selected_blade}",
        ]
        y = 180
        for label in labels:
            text = self.engine.font_medium.render(label, True, (220, 220, 255))
            surface.blit(text, (80, y))
            y += 50
        back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Dashboard")
        back_button.draw(surface, self.engine.font_medium)


class SettingsScreen(SceneBase):
    def start(self):
        self.sound_enabled = getattr(self.engine, "sound_enabled", True)
        self.webcam_enabled = getattr(self.engine, "webcam_enabled", True)
        self.fullscreen = getattr(self.engine, "fullscreen", False)
        self.music_volume = getattr(self.engine, "music_volume", 0.7)
        self.update_buttons()
        self.message = ""

    def update_buttons(self):
        x = 80
        y = 180
        gap = 80
        self.buttons = [
            ("sound", Button((x, y, 440, 60), f"Sound: {'On' if self.sound_enabled else 'Off'}")),
            ("volume_down", Button((x, y + gap, 210, 60), "Volume -")),
            ("volume_up", Button((x + 230, y + gap, 210, 60), "Volume +")),
            ("fullscreen", Button((x, y + gap * 2, 440, 60), f"Fullscreen: {'On' if self.fullscreen else 'Off'}")),
            ("webcam", Button((x, y + gap * 3, 440, 60), f"Webcam: {'Enabled' if self.webcam_enabled else 'Disabled'}")),
        ]
        self.back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Main Menu")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for key, button in self.buttons:
                if button.is_clicked(event.pos):
                    if key == "sound":
                        self.sound_enabled = not self.sound_enabled
                        self.engine.sound_enabled = self.sound_enabled
                    elif key == "volume_down":
                        self.engine.music_volume = max(0.0, min(1.0, self.engine.music_volume - 0.1))
                    elif key == "volume_up":
                        self.engine.music_volume = max(0.0, min(1.0, self.engine.music_volume + 0.1))
                    elif key == "fullscreen":
                        self.engine.toggle_fullscreen()
                        self.fullscreen = self.engine.fullscreen
                    elif key == "webcam":
                        self.webcam_enabled = not self.webcam_enabled
                        self.engine.webcam_enabled = self.webcam_enabled
                    self.update_buttons()
                    return
            if self.back_button.is_clicked(event.pos):
                self.engine.scene_manager.go_to(MainMenuScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("SETTINGS", True, (200, 220, 255))
        surface.blit(title, (80, 80))
        for _, button in self.buttons:
            button.draw(surface, self.engine.font_medium)
        self.back_button.draw(surface, self.engine.font_medium)
        status_lines = [
            f"Music Volume: {self.engine.music_volume:.1f}",
            f"Sound Enabled: {'Yes' if self.engine.sound_enabled else 'No'}",
            f"Webcam Tracking: {'On' if self.engine.webcam_enabled else 'Off'}",
            f"Fullscreen Mode: {'Yes' if self.engine.fullscreen else 'No'}",
        ]
        y = 520
        for line in status_lines:
            text = self.engine.font_small.render(line, True, (180, 210, 235))
            surface.blit(text, (80, y))
            y += 30


class AboutUsScreen(SceneBase):
    def start(self):
        self.lines = [
            "Fruit X Arena is a cinematic fruit slicing experience.",
            "Designed for fast finger swipes and responsive hand-tracking.",
            "Collect blades, level up, and climb the leaderboard.",
            "Built with Python, Pygame, and real-time webcam interaction.",
            "Our mission is to make your everyday arcade feel futuristic.",
        ]
        self.back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Menu")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.back_button.is_clicked(event.pos):
            self.engine.scene_manager.go_to(MainMenuScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("ABOUT US", True, (120, 255, 190))
        surface.blit(title, (80, 80))
        y = 170
        for line in self.lines:
            text = self.engine.font_medium.render(line, True, (220, 220, 255))
            surface.blit(text, (80, y))
            y += 50
        self.back_button.draw(surface, self.engine.font_medium)


class HelpScreen(SceneBase):
    def start(self):
        self.instructions = [
            "Move your hand smoothly in front of the webcam to slice fruit.",
            "Press 'Play Game' to start a hand-tracking session.",
            "Use the Settings menu to toggle webcam tracking and sound.",
            "Check the Dashboard for progress, coins, and your top score.",
            "Visit Updates to see the latest game improvements.",
        ]
        self.back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Menu")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.back_button.is_clicked(event.pos):
            self.engine.scene_manager.go_to(MainMenuScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("HELP & CONTROLS", True, (180, 220, 255))
        surface.blit(title, (80, 80))
        y = 170
        for line in self.instructions:
            text = self.engine.font_medium.render(line, True, (220, 230, 245))
            surface.blit(text, (80, y))
            y += 48
        self.back_button.draw(surface, self.engine.font_medium)


class UpdatesScreen(SceneBase):
    def start(self):
        self.notes = [
            "v1.2 - Added realistic leaderboard, dashboard, and auto-login.",
            "v1.1 - Improved hand-tracking collision and debug overlay.",
            "v1.0 - Core gameplay, fruit effects, and blade collection system.",
            "Stay tuned for future skins, powerups, and multiplayer." ,
        ]
        self.back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Menu")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.back_button.is_clicked(event.pos):
            self.engine.scene_manager.go_to(MainMenuScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("UPDATES", True, (180, 255, 200))
        surface.blit(title, (80, 80))
        y = 170
        for note in self.notes:
            text = self.engine.font_medium.render(note, True, (220, 220, 255))
            surface.blit(text, (80, y))
            y += 50
        self.back_button.draw(surface, self.engine.font_medium)


class AchievementsScreen(SceneBase):
    def start(self):
        self.achievements = self.engine.user_profile.achievements or ["First Slice", "Combo Master", "Blade Collector"]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if pygame.Rect(80, self.engine.height - 100, 240, 55).collidepoint(event.pos):
                self.engine.scene_manager.go_to(DashboardScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        self.draw_menu_background(surface)
        title = self.engine.font_large.render("ACHIEVEMENTS", True, (140, 255, 230))
        surface.blit(title, (80, 80))
        y = 180
        for achievement in self.achievements:
            text = self.engine.font_medium.render(f"• {achievement}", True, (230, 230, 255))
            surface.blit(text, (80, y))
            y += 50
        back_button = Button((80, self.engine.height - 100, 240, 55), "Back to Dashboard")
        back_button.draw(surface, self.engine.font_medium)


class GameplayScreen(SceneBase):
    def start(self):
        self.score = 0
        self.combo = 0
        self.time_alive = 0.0
        self.game_over = False
        self.trail_points = []
        self.effect_color = (0, 255, 220)
        self.lives = 3
        self.restart_button = Button((self.engine.width - 160, 20, 140, 44), "Restart")
        self.pause_button = Button((self.engine.width - 320, 20, 140, 44), "Pause")
        self.paused = False
        self.timer = 90.0
        self.best = getattr(self.engine.user_profile, "high_score", 0)
        self.heart_icon = None
        self.show_debug = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.engine.user_profile.high_score = max(self.engine.user_profile.high_score, self.score)
            self.engine.database.save_profile(self.engine.user_profile)
            self.engine.leaderboard.submit_score(self.engine.user_profile, self.score)
            self.engine.scene_manager.go_to(GameOverScreen(self.engine, self.score))
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.restart_button.is_clicked(event.pos):
                # reset game state
                self.score = 0
                self.combo = 0
                self.lives = 3
                self.engine.fruit_manager.active.clear()
                self.engine.fruit_manager.combo = 0
                self.engine.particles = self.engine.particles.__class__()
                return
            if self.pause_button.is_clicked(event.pos):
                self.paused = not self.paused
                return

    def update(self, dt):
        if self.paused:
            return
        self.time_alive += dt
        if hasattr(self.engine, "powerups"):
            self.engine.powerups.update(dt)

        if hasattr(self.engine, "effects") and self.engine.effects:
            self.engine.effects.update(dt)

        self.engine.fruit_manager.update(dt)
        hand_data = self.engine.hand_tracker.read()
        if hand_data and hand_data["blade_points"]:
            # Map camera coordinates to game surface coordinates
            frame = self.engine.hand_tracker.frame
            mapped = []
            if frame is not None:
                cam_h, cam_w = frame.shape[:2]
                sx = self.engine.width / cam_w
                sy = self.engine.height / cam_h
                for (x, y) in hand_data["blade_points"]:
                    mx = int(x * sx)
                    my = int(y * sy)
                    mapped.append((mx, my))
            else:
                mapped = hand_data["blade_points"]

            self.trail_points = mapped[-8:]
            if len(self.trail_points) >= 2:
                start = self.trail_points[-2]
                end = self.trail_points[-1]
                # add neon trail effect
                if hasattr(self.engine, "effects"):
                    try:
                        self.engine.effects.add_neon_trail(self.trail_points[-6:], color=(40, 200, 255))
                    except Exception:
                        pass
                sliced = self.engine.fruit_manager.slice_with_line(start, end)
                if sliced > 0:
                    points_value = 100 * sliced
                    if hasattr(self.engine, "powerups") and self.engine.powerups.has_powerup(PowerupType.DOUBLE_SCORE):
                        points_value *= 2
                    self.score += points_value
                    self.combo += sliced
                    # visual + sound
                    if hasattr(self.engine, "effects"):
                        self.engine.effects.popup_score(end, f"+{points_value}")
                    if hasattr(self.engine, "sound_manager") and self.engine.sound_manager:
                        self.engine.sound_manager.play_slice()
                    # combo sound and screen shake
                    if self.combo > 1:
                        if hasattr(self.engine, "sound_manager") and self.engine.sound_manager:
                            self.engine.sound_manager.play_combo()
                        if hasattr(self.engine, "effects"):
                            self.engine.effects.shake = max(self.engine.effects.shake, min(22.0, 4 + self.combo * 2))
                else:
                    if hand_data["swipe_direction"] == "Down":
                        self.combo = 0
        else:
            self.trail_points = []
        if self.engine.user_profile.coins < 0:
            self.game_over = True
        if self.game_over:
            self.engine.scene_manager.go_to(GameOverScreen(self.engine, self.score))
        # decrease timer
        self.timer = max(0.0, self.timer - dt)
        if self.timer <= 0.0:
            # end round
            self.engine.user_profile.high_score = max(self.engine.user_profile.high_score, self.score)
            self.engine.database.save_profile(self.engine.user_profile)
            self.engine.leaderboard.submit_score(self.engine.user_profile, self.score)
            self.engine.scene_manager.go_to(GameOverScreen(self.engine, self.score))

    def draw(self, surface):
        # Draw webcam frame as main full-screen background to satisfy requirements
        if self.engine.hand_tracker and self.engine.hand_tracker.frame is not None:
            try:
                frame = self.engine.hand_tracker.frame
                frame_resized = cv2.resize(frame, (self.engine.width, self.engine.height))
                frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                frame_transposed = np.transpose(frame_rgb, (1, 0, 2))
                preview_surface = pygame.surfarray.make_surface(frame_transposed)
                preview_surface = preview_surface.convert()
                # apply screen shake offset
                shake_off = (0, 0)
                if hasattr(self.engine, "effects") and self.engine.effects:
                    s = int(self.engine.effects.shake)
                    if s > 0:
                        shake_off = (int(random.uniform(-s, s)), int(random.uniform(-s, s)))
                surface.blit(preview_surface, shake_off)
            except Exception:
                self.draw_game_background(surface)
        else:
            self.draw_game_background(surface)

        # Draw fruits and effects on top of the webcam feed
        self.engine.fruit_manager.draw(surface)
        if hasattr(self.engine, "effects"):
            try:
                self.engine.effects.draw(surface, font=self.engine.font_small)
            except Exception:
                pass
        # draw neon trail (additional) and lightning flicker
        if self.trail_points:
            for i in range(1, len(self.trail_points)):
                start = self.trail_points[i - 1]
                end = self.trail_points[i]
                # outer glow
                for w, col in [(22, (20, 140, 220)), (12, (30, 180, 240)), (6, (80, 230, 255))]:
                    pygame.draw.line(surface, col, start, end, w)
                pygame.draw.line(surface, (200, 255, 255), start, end, 3)
            # lightning sparks
            if random.random() < 0.35:
                for p in self.trail_points[::2]:
                    r = random.randint(2, 6)
                    pygame.draw.circle(surface, (180, 230, 255), p, r)
        overlay = self.engine.font_large.render(f"{self.score}", True, (80, 240, 255))
        surface.blit(overlay, (80, 18))
        combo_text = self.engine.font_medium.render(f"Combo: {self.combo}", True, (200, 200, 255))
        surface.blit(combo_text, (80, 88))
        status = self.engine.font_small.render(f"Blade: {self.engine.user_profile.selected_blade}  |  Coins: {self.engine.user_profile.coins}", True, (180, 220, 255))
        surface.blit(status, (80, 90))
        # draw timer and lives
        timer_text = self.engine.font_medium.render(f"Time: {int(self.timer)}s", True, (200, 220, 255))
        surface.blit(timer_text, (self.engine.width - timer_text.get_width() - 80, 18))
        lives_text = self.engine.font_medium.render(f"Lives: {self.lives}", True, (255, 140, 140))
        surface.blit(lives_text, (self.engine.width - lives_text.get_width() - 80, 64))
        best_text = self.engine.font_small.render(f"Best: {self.best}", True, (200, 200, 255))
        surface.blit(best_text, (self.engine.width - best_text.get_width() - 80, 104))
        self.pause_button.draw(surface, self.engine.font_small, primary=False)
        self.restart_button.draw(surface, self.engine.font_small, primary=False)
        if hand_data := self.engine.hand_tracker.hand_summary:
            direction = self.engine.font_small.render(f"Hand: {hand_data.get('hand_type')}  Swipe: {hand_data.get('swipe_direction')}  Speed: {int(hand_data.get('speed', 0))}", True, (180, 220, 255))
            surface.blit(direction, (80, 130))


class GameOverScreen(SceneBase):
    def __init__(self, engine, score=0):
        super().__init__(engine)
        self.score = score

    def start(self):
        self.retry_button = Button((self.engine.width // 2 - 140, self.engine.height // 2 + 60, 280, 60), "Retry")
        self.dashboard_button = Button((self.engine.width // 2 - 140, self.engine.height // 2 + 140, 280, 60), "Dashboard")
        if hasattr(self.engine, "sound_manager") and self.engine.sound_manager:
            self.engine.sound_manager.play_gameover()
        elif hasattr(self.engine, "assets"):
            self.engine.assets.play_sound("gameover")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.retry_button.is_clicked(event.pos):
                from engine.modern_gameplay import ModernGameplayScreen
                self.engine.scene_manager.go_to(ModernGameplayScreen(self.engine))
            elif self.dashboard_button.is_clicked(event.pos):
                self.engine.scene_manager.go_to(DashboardScreen(self.engine))

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((8, 4, 16))
        title = self.engine.font_large.render("GAME OVER", True, (255, 80, 120))
        surface.blit(title, (self.engine.width // 2 - title.get_width() / 2, 140))
        score_text = self.engine.font_medium.render(f"Final Score: {self.score}", True, (220, 220, 255))
        surface.blit(score_text, (self.engine.width // 2 - score_text.get_width() / 2, 260))
        self.retry_button.draw(surface, self.engine.font_medium)
        self.dashboard_button.draw(surface, self.engine.font_medium)
