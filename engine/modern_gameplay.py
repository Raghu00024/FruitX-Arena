"""Modern Fruit Ninja-style GameplayScreen with advanced features."""
import pygame
from engine.scene_manager import SceneBase
from engine.powerup_system import PowerupType
from engine.effects_modern import FloatingText, ScreenShake, ComboGlow, NeonTrail


class ModernGameplayScreen(SceneBase):
    """Modern fruit slicing game with lives, timer, pause, and advanced effects."""
    
    def start(self):
        # Game state
        self.score = 0
        self.high_score = self.engine.user_profile.high_score or 0
        self.combo = 0
        self.lives = 3
        self.time_alive = 0.0
        self.game_over = False
        self.paused = False
        self.pause_time = 0.0
        
        # Effects
        self.trail_points = []
        self.previous_hand_pos = None
        self.floating_texts = []
        self.screen_shakes = []
        self.combo_glow = None
        self.neon_trail = NeonTrail()
        self.effect_color = (0, 255, 220)
        
        # UI elements
        self.pause_button_rect = pygame.Rect(self.engine.width - 120, 20, 100, 50)
        self.debug_overlay_enabled = False
        self.debug_hint_timer = 8.0
        
        # Sound and music
        if hasattr(self.engine, "sound_manager"):
            self.engine.sound_manager.play_background(loops=-1)
    
    def handle_event(self, event):
        if self.game_over:
            return
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._end_game()
            elif event.key == pygame.K_SPACE:
                self.paused = not self.paused
                self.pause_time = self.time_alive
            elif event.key == pygame.K_d:
                self.debug_overlay_enabled = not self.debug_overlay_enabled
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.pause_button_rect.collidepoint(event.pos):
                self.paused = not self.paused
                self.pause_time = self.time_alive
    
    def update(self, dt: float):
        if self.game_over:
            return
        
        if self.paused:
            return
        
        self.time_alive += dt
        
        # Update powerups
        if hasattr(self.engine, "powerups"):
            self.engine.powerups.update(dt)
            time_frozen = self.engine.powerups.is_time_frozen()
            if not time_frozen:
                self.engine.fruit_manager.update(dt)
        else:
            self.engine.fruit_manager.update(dt)
        
        # Read hand tracking
        hand_data = {}
        if getattr(self.engine, "webcam_enabled", True) and getattr(self.engine, "hand_tracker", None):
            hand_data = self.engine.hand_tracker.read() or {}
        
        if hand_data and hand_data["blade_points"]:
            frame = self.engine.hand_tracker.frame
            if frame is not None:
                cam_h, cam_w = frame.shape[:2]
                sx = self.engine.width / cam_w
                sy = self.engine.height / cam_h
                # Map each hand tracker point to game screen coordinates
                new_points = [
                    (int(x * sx), int(y * sy)) for (x, y) in hand_data["blade_points"]
                ]
                # Accumulate points across frames to build a blade trail
                if new_points:
                    current_pos = new_points[-1]  # Use the latest hand position
                    # Only add if position changed enough to avoid duplicates
                    if self.previous_hand_pos is None or self._distance(current_pos, self.previous_hand_pos) > 2:
                        self.trail_points.append(current_pos)
                        self.previous_hand_pos = current_pos
                        # Keep only last 20 points for collision detection
                        if len(self.trail_points) > 20:
                            self.trail_points = self.trail_points[-20:]

            # Add to neon trail using game-space coordinates
            if self.trail_points:
                self.neon_trail.add_point(self.trail_points[-1])

            # Detect slicing along the drawn blade path
            if len(self.trail_points) >= 2:
                start = self.trail_points[-2]
                end = self.trail_points[-1]
                extra_tolerance = 18 if hand_data.get("speed", 0.0) > 250 else 14
                sliced = self.engine.fruit_manager.slice_with_line(start, end, extra_tolerance)

                if sliced > 0:
                    if hasattr(self.engine, "sound_manager"):
                        self.engine.sound_manager.play_slice()

                    multiplier = 1.0
                    if hasattr(self.engine, "powerups"):
                        multiplier = self.engine.powerups.get_score_multiplier()

                    score_gained = int(sliced * 100 * multiplier)
                    self.score += score_gained
                    self.combo += sliced

                    if self.trail_points:
                        self.floating_texts.append(
                            FloatingText(f"+{score_gained}", self.trail_points[-1], (100, 255, 100), duration=1.0)
                        )

                    if self.combo > 5:
                        intensity = min(15, self.combo * 1.5)
                        self.screen_shakes.append(ScreenShake(intensity=intensity, duration=0.2))
                        if hasattr(self.engine, "sound_manager"):
                            self.engine.sound_manager.play_combo()

                    if self.combo > 3:
                        self.combo_glow = ComboGlow(self.combo)
                else:
                    if hand_data["swipe_direction"] == "Down":
                        self.combo = 0
                        self.combo_glow = None
        else:
            # No hand data, clear trail gradually
            if len(self.trail_points) > 0:
                self.trail_points = []
        
        # Update effects
        self.neon_trail.update(dt)
        self.floating_texts = [ft for ft in self.floating_texts if ft.update(dt)]
        self.screen_shakes = [ss for ss in self.screen_shakes if ss.update(dt)]
        if self.combo_glow:
            self.combo_glow.update(dt)
        if self.debug_hint_timer > 0:
            self.debug_hint_timer = max(0.0, self.debug_hint_timer - dt)
        
        # Check game over condition (no more lives)
        if self.engine.user_profile.coins < 0:
            self.engine.user_profile.coins = 0
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
        if self.score > self.high_score:
            self.high_score = self.score
    
    def draw(self, surface):
        # Get screen shake offset
        shake_offset = (0, 0)
        for ss in self.screen_shakes:
            offset = ss.get_offset()
            shake_offset = (shake_offset[0] + offset[0], shake_offset[1] + offset[1])
        
        # Draw game background (webcam)
        self.draw_game_background(surface)
        
        # Draw webcam preview as transparent overlay when enabled
        if getattr(self.engine, "webcam_enabled", True) and self.engine.hand_tracker:
            preview_rect = (20, 20, self.engine.width - 40, self.engine.height - 40)
            self.engine.hand_tracker.draw_preview(surface, preview_rect, alpha=80)
        
        # Draw fruits
        self.engine.fruit_manager.draw(surface)
        if self.debug_overlay_enabled:
            self._draw_debug_overlay(surface)
        
        # Draw floating score texts
        for ft in self.floating_texts:
            ft.draw(surface, self.engine.font_medium, offset=shake_offset)
        
        # Draw neon trail
        self.neon_trail.draw(surface)
        
        # Draw combo glow
        if self.combo_glow:
            size = self.combo_glow.get_size()
            color = self.combo_glow.get_color()
            if self.trail_points:
                pos = self.trail_points[-1]
                pygame.draw.circle(surface, color, (int(pos[0] + shake_offset[0]), int(pos[1] + shake_offset[1])), size, 3)
        
        # Draw UI overlay
        self._draw_ui(surface, shake_offset)
        
        # Draw pause overlay
        if self.paused:
            self._draw_pause_overlay(surface)
        
        # Draw game over
        if self.game_over:
            self._draw_game_over_overlay(surface)
    
    def _draw_ui(self, surface, shake_offset=(0, 0)):
        # Semi-transparent UI background at top
        ui_bg = pygame.Surface((self.engine.width, 100), pygame.SRCALPHA)
        ui_bg.fill((10, 10, 20, 180))
        surface.blit(ui_bg, (0, 0))
        
        # Score display
        score_text = self.engine.font_large.render(f"{self.score}", True, (0, 255, 150))
        surface.blit(score_text, (30, 20))
        
        score_label = self.engine.font_small.render("SCORE", True, (150, 200, 255))
        surface.blit(score_label, (30, 60))
        
        # High score
        high_text = self.engine.font_medium.render(f"Best: {self.high_score}", True, (200, 150, 255))
        surface.blit(high_text, (self.engine.width // 2 - high_text.get_width() // 2, 20))
        
        # Combo counter
        if self.combo > 0:
            combo_text = self.engine.font_large.render(f"x{self.combo}", True, (255, 100, 100))
            surface.blit(combo_text, (self.engine.width - 200, 20))
            
            combo_label = self.engine.font_small.render("COMBO", True, (255, 150, 100))
            surface.blit(combo_label, (self.engine.width - 200, 60))
        
        # Lives (hearts)
        heart = "❤"
        lives_text = self.engine.font_medium.render(f"{heart} x{self.lives}", True, (255, 50, 100))
        surface.blit(lives_text, (self.engine.width - 150, 70))
        
        # Timer
        time_display = f"{int(self.time_alive)}s"
        timer_text = self.engine.font_small.render(time_display, True, (100, 200, 255))
        surface.blit(timer_text, (self.engine.width // 2 - timer_text.get_width() // 2, 60))
        
        # Powerup display
        if hasattr(self.engine, "powerups") and self.engine.powerups.active_powerups:
            powerup_y = 120
            for powerup in self.engine.powerups.active_powerups[:3]:
                remaining = powerup.remaining_time(self.engine.powerups.current_time)
                color = self.engine.powerups.get_color(powerup.type)
                pu_text = self.engine.font_xsmall.render(f"{powerup.type.value}: {remaining:.1f}s", True, color)
                surface.blit(pu_text, (30, powerup_y))
                powerup_y += 25
        
        # Pause button
        pygame.draw.rect(surface, (100, 200, 255), self.pause_button_rect, border_radius=8)
        pause_text = self.engine.font_small.render("PAUSE", True, (10, 10, 20))
        surface.blit(pause_text, (self.pause_button_rect.centerx - pause_text.get_width() // 2, self.pause_button_rect.centery - pause_text.get_height() // 2))
        
        # Blade info
        blade_info = self.engine.font_xsmall.render(f"Blade: {self.engine.user_profile.selected_blade}", True, (180, 220, 255))
        surface.blit(blade_info, (30, self.engine.height - 40))
        if self.debug_hint_timer > 0 or self.debug_overlay_enabled:
            debug_hint = self.engine.font_xsmall.render("Press D to toggle debug overlay", True, (180, 200, 255))
            surface.blit(debug_hint, (self.engine.width - debug_hint.get_width() - 20, self.engine.height - 40))
        debug_status = "ON" if self.debug_overlay_enabled else "OFF"
        debug_text = self.engine.font_xsmall.render(f"Debug: {debug_status}", True, (255, 200, 80) if self.debug_overlay_enabled else (160, 160, 160))
        surface.blit(debug_text, (self.engine.width - debug_text.get_width() - 20, self.engine.height - 60))

    def _distance(self, p1, p2):
        """Calculate Euclidean distance between two points."""
        return ((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2) ** 0.5

    def _draw_debug_overlay(self, surface):
        import pygame

        if not self.trail_points:
            return

        # Blade path and finger tip coordinates
        for i in range(1, len(self.trail_points)):
            pygame.draw.line(surface, (0, 255, 180), self.trail_points[i - 1], self.trail_points[i], 3)
        tip = self.trail_points[-1]
        pygame.draw.circle(surface, (255, 255, 100), tip, 12, 2)
        coord_text = self.engine.font_small.render(f"Tip: {tip[0]}, {tip[1]}", True, (255, 255, 255))
        surface.blit(coord_text, (tip[0] + 16, tip[1] - 20))

        # Draw fruit hitboxes for debugging
        for fruit in self.engine.fruit_manager.active:
            pygame.draw.circle(surface, (255, 100, 100), (int(fruit.pos[0]), int(fruit.pos[1])), int(fruit.radius), 2)
            pygame.draw.circle(surface, (100, 255, 255), (int(fruit.pos[0]), int(fruit.pos[1])), int(fruit.radius + 18), 1)
    
    def _draw_pause_overlay(self, surface):
        overlay = pygame.Surface((self.engine.width, self.engine.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        pause_text = self.engine.font_large.render("PAUSED", True, (0, 255, 220))
        surface.blit(pause_text, (self.engine.width // 2 - pause_text.get_width() // 2, self.engine.height // 2 - 100))
        
        resume_text = self.engine.font_medium.render("Press SPACE to Resume", True, (200, 220, 255))
        surface.blit(resume_text, (self.engine.width // 2 - resume_text.get_width() // 2, self.engine.height // 2))
    
    def _draw_game_over_overlay(self, surface):
        overlay = pygame.Surface((self.engine.width, self.engine.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        surface.blit(overlay, (0, 0))
        
        over_text = self.engine.font_large.render("GAME OVER", True, (255, 100, 100))
        surface.blit(over_text, (self.engine.width // 2 - over_text.get_width() // 2, self.engine.height // 2 - 150))
        
        score_text = self.engine.font_medium.render(f"Final Score: {self.score}", True, (220, 220, 255))
        surface.blit(score_text, (self.engine.width // 2 - score_text.get_width() // 2, self.engine.height // 2 - 50))
        
        combo_text = self.engine.font_medium.render(f"Best Combo: {self.combo}", True, (255, 150, 100))
        surface.blit(combo_text, (self.engine.width // 2 - combo_text.get_width() // 2, self.engine.height // 2 + 20))
        
        time_text = self.engine.font_small.render(f"Time: {int(self.time_alive)}s", True, (150, 200, 255))
        surface.blit(time_text, (self.engine.width // 2 - time_text.get_width() // 2, self.engine.height // 2 + 80))
        
        restart_text = self.engine.font_small.render("Press ESC to return to Dashboard", True, (100, 255, 100))
        surface.blit(restart_text, (self.engine.width // 2 - restart_text.get_width() // 2, self.engine.height // 2 + 150))
    
    def _end_game(self):
        """End the game and save results."""
        # Update best score
        self.engine.user_profile.high_score = max(self.engine.user_profile.high_score, self.score)
        self.engine.user_profile.award_coins(self.score // 10)
        
        # Save profile
        if hasattr(self.engine, "database"):
            self.engine.database.save_profile(self.engine.user_profile)
        
        # Submit to leaderboard
        if hasattr(self.engine, "leaderboard"):
            self.engine.leaderboard.submit_score(self.engine.user_profile, self.score)
        
        # Stop music
        if hasattr(self.engine, "sound_manager"):
            self.engine.sound_manager.play_gameover()
            self.engine.sound_manager.stop_background()
        
        # Go to dashboard
        from ui.screens.screen_manager import DashboardScreen
        self.engine.scene_manager.go_to(DashboardScreen(self.engine))
