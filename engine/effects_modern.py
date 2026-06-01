import random
import math


class FloatingText:
    """Floating score text that drifts upward and fades out."""
    
    def __init__(self, text: str, pos: tuple, color: tuple, duration: float = 1.0):
        self.text = text
        self.x, self.y = float(pos[0]), float(pos[1])
        self.color = color
        self.duration = duration
        self.age = 0.0
    
    def update(self, dt: float) -> bool:
        self.age += dt
        self.y -= 60 * dt
        return self.age < self.duration
    
    def get_alpha(self) -> int:
        return max(0, int(255 * (1.0 - self.age / self.duration)))
    
    def draw(self, surface, font, offset=(0, 0)):
        import pygame
        text_surf = font.render(self.text, True, self.color)
        text_surf.set_alpha(self.get_alpha())
        surface.blit(text_surf, (int(self.x + offset[0]) - text_surf.get_width() // 2, int(self.y + offset[1])))


class ScreenShake:
    """Screen shake effect for combo milestones."""
    
    def __init__(self, intensity: float = 10.0, duration: float = 0.3):
        self.intensity = intensity
        self.duration = duration
        self.age = 0.0
    
    def update(self, dt: float) -> bool:
        self.age += dt
        return self.age < self.duration
    
    def get_offset(self) -> tuple:
        if self.age >= self.duration:
            return (0, 0)
        
        progress = self.age / self.duration
        falloff = 1.0 - progress
        offset_x = random.randint(-int(self.intensity * falloff), int(self.intensity * falloff))
        offset_y = random.randint(-int(self.intensity * falloff), int(self.intensity * falloff))
        return (offset_x, offset_y)


class ComboGlow:
    """Pulsing glow effect for high combos."""
    
    def __init__(self, combo: int):
        self.combo = combo
        self.pulse_time = 0.0
        self.base_size = 50 + combo * 5
    
    def update(self, dt: float) -> None:
        self.pulse_time += dt
    
    def get_size(self) -> int:
        pulse = math.sin(self.pulse_time * 8) * 0.3 + 0.7
        return int(self.base_size * pulse)
    
    def get_color(self) -> tuple:
        hue_shift = (self.pulse_time * 360) % 360
        if hue_shift < 60:
            return (255, int(hue_shift * 4.25), 0)
        elif hue_shift < 120:
            return (int(255 - (hue_shift - 60) * 4.25), 255, 0)
        elif hue_shift < 180:
            return (0, 255, int((hue_shift - 120) * 4.25))
        elif hue_shift < 240:
            return (0, int(255 - (hue_shift - 180) * 4.25), 255)
        elif hue_shift < 300:
            return (int((hue_shift - 240) * 4.25), 0, 255)
        else:
            return (255, 0, int(255 - (hue_shift - 300) * 4.25))


class NeonTrail:
    """Glowing neon trail behind the blade."""
    
    def __init__(self, max_points: int = 20):
        self.points = []
        self.max_points = max_points
        self.ages = []
    
    def add_point(self, pos: tuple) -> None:
        self.points.append(pos)
        self.ages.append(0.0)
        if len(self.points) > self.max_points:
            self.points.pop(0)
            self.ages.pop(0)
    
    def update(self, dt: float) -> None:
        for i in range(len(self.ages)):
            self.ages[i] += dt
    
    def draw(self, surface):
        import pygame
        if len(self.points) < 2:
            return
        
        for i in range(1, len(self.points)):
            age_ratio = self.ages[i] / 0.5
            alpha = max(0, int(255 * (1.0 - age_ratio)))
            green = 200 + int(55 * (1.0 - age_ratio))
            green = max(0, min(255, green))
            color = (0, green, 255)
            
            start = self.points[i - 1]
            end = self.points[i]
            width = max(1, int(20 * (1.0 - age_ratio)))
            
            pygame.draw.line(surface, color, start, end, width)
    
    def clear(self) -> None:
        self.points.clear()
        self.ages.clear()


# Helper function for importing math
import math
