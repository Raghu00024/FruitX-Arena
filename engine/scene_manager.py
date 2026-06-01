try:
    import pygame
except ImportError:
    pygame = None


class SceneBase:
    def __init__(self, engine):
        self.engine = engine

    def start(self):
        pass

    def draw_menu_background(self, surface):
        if hasattr(self.engine, "assets"):
            bg = self.engine.assets.get_menu_background()
            if bg:
                # Scale background maintaining aspect ratio to fill screen
                bg_width, bg_height = bg.get_size()
                aspect_ratio = bg_width / bg_height
                screen_aspect = self.engine.width / self.engine.height
                
                if screen_aspect > aspect_ratio:
                    # Screen is wider, scale by width
                    new_width = self.engine.width
                    new_height = int(self.engine.width / aspect_ratio)
                else:
                    # Screen is taller, scale by height
                    new_height = self.engine.height
                    new_width = int(self.engine.height * aspect_ratio)
                
                scaled_bg = pygame.transform.smoothscale(bg, (new_width, new_height))
                x_offset = (self.engine.width - new_width) // 2
                y_offset = (self.engine.height - new_height) // 2
                surface.blit(scaled_bg, (x_offset, y_offset))
                return
        surface.fill((6, 8, 24))

    def draw_game_background(self, surface):
        if hasattr(self.engine, "assets"):
            bg = self.engine.assets.get_game_background()
            if bg:
                # Scale background maintaining aspect ratio to fill screen
                bg_width, bg_height = bg.get_size()
                aspect_ratio = bg_width / bg_height
                screen_aspect = self.engine.width / self.engine.height
                
                if screen_aspect > aspect_ratio:
                    # Screen is wider, scale by width
                    new_width = self.engine.width
                    new_height = int(self.engine.width / aspect_ratio)
                else:
                    # Screen is taller, scale by height
                    new_height = self.engine.height
                    new_width = int(self.engine.height * aspect_ratio)
                
                scaled_bg = pygame.transform.smoothscale(bg, (new_width, new_height))
                x_offset = (self.engine.width - new_width) // 2
                y_offset = (self.engine.height - new_height) // 2
                surface.blit(scaled_bg, (x_offset, y_offset))
                return
        surface.fill((2, 4, 14))

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass


class SceneManager:
    def __init__(self, engine):
        self.engine = engine
        self.scene = None

    def go_to(self, scene):
        self.scene = scene
        self.scene.start()

    def handle_event(self, event):
        if self.scene:
            self.scene.handle_event(event)

    def update(self, dt):
        if self.scene:
            self.scene.update(dt)

    def draw(self, surface):
        if self.scene:
            self.scene.draw(surface)
