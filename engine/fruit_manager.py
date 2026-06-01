import random
import math
from dataclasses import dataclass, field
from typing import Optional
from effects.particle_system import ParticleManager
from engine.powerup_system import PowerupType


@dataclass
class Fruit:
    name: str
    pos: list
    velocity: list
    radius: int
    color: tuple
    score: int
    rotation: float
    spin: float
    is_bomb: bool = False
    alive: bool = True
    split_count: int = 0
    image_surface: Optional["pygame.Surface"] = None

    def update(self, dt: float):
        # Keep fruits moving upward smoothly. There is no downward gravity effect.
        self.pos[0] += self.velocity[0] * dt
        self.pos[1] += self.velocity[1] * dt
        self.rotation += self.spin * dt
        if self.pos[1] + self.radius < 0:
            self.alive = False

    def draw(self, surface, offset=(0, 0), font=None):
        import pygame
        x, y = self.pos
        if self.image_surface:
            try:
                rotated = pygame.transform.rotozoom(self.image_surface, self.rotation, 1)
                rect = rotated.get_rect(center=(int(x), int(y)))
                surface.blit(rotated, rect)
                return
            except Exception:
                pass

        pygame.draw.circle(surface, self.color, (int(x), int(y)), self.radius)
        if self.is_bomb:
            pygame.draw.circle(surface, (20, 20, 20), (int(x), int(y)), self.radius - 6)
            pygame.draw.line(surface, (255, 120, 0), (int(x - self.radius * 0.5), int(y)), (int(x + self.radius * 0.5), int(y)), 3)
            pygame.draw.rect(surface, (255, 255, 255), (int(x - 4), int(y - self.radius * 0.8), 8, 16))
        else:
            if font:
                label = font.render(self.name[0], True, (255, 255, 255))
                surface.blit(label, (int(x - label.get_width() / 2), int(y - label.get_height() / 2)))


class FruitManager:
    FRUIT_TYPES = [
        ("Apple", (235, 50, 80), 100),
        ("Banana", (240, 220, 40), 80),
        ("Orange", (245, 140, 30), 90),
        ("Pineapple", (220, 180, 40), 140),
        ("Watermelon", (124, 225, 76), 160),
    ]
    MIN_ACTIVE_FRUITS = 7
    BASE_SPAWN_INTERVAL = 0.55
    MAX_SPAWN_INTERVAL = 0.9
    SPAWN_SIDE_PADDING = 80

    def __init__(self, engine):
        self.engine = engine
        self.active = []
        self.spawn_timer = 0.0
        self.combo = 0
        self.particle_manager = ParticleManager()

    def update(self, dt: float):
        self.spawn_timer += dt

        # Apply freeze effect
        time_mult = 1.0
        if hasattr(self.engine, "powerups") and self.engine.powerups.is_time_frozen():
            time_mult = 0.2  # Slow down time

        dt_adjusted = dt * time_mult

        # Maintain a smooth upward flow with multiple active fruits.
        if len(self.active) < self.MIN_ACTIVE_FRUITS:
            spawn_interval = self.BASE_SPAWN_INTERVAL * 0.35
        else:
            spawn_interval = random.uniform(self.BASE_SPAWN_INTERVAL, self.MAX_SPAWN_INTERVAL)

        if hasattr(self.engine, "powerups") and self.engine.powerups.has_powerup(PowerupType.FRENZY_MODE):
            spawn_interval *= 0.6

        if self.spawn_timer > spawn_interval:
            self.spawn_timer = 0.0
            if random.random() < 0.08:
                self.spawn_powerup()
            else:
                self.spawn_fruit()

        for fruit in self.active:
            fruit.update(dt_adjusted)

            # Magnet effect: pull fruits toward hand
            if hasattr(self.engine, "powerups") and self.engine.powerups.is_magnet_active():
                if hasattr(self.engine.hand_tracker, "last_tip") and self.engine.hand_tracker.last_tip:
                    tip = self.engine.hand_tracker.last_tip
                    frame = self.engine.hand_tracker.frame
                    if frame is not None:
                        cam_h, cam_w = frame.shape[:2]
                        sx = self.engine.width / cam_w
                        sy = self.engine.height / cam_h
                        target = (int(tip[0] * sx), int(tip[1] * sy))
                        dx = target[0] - fruit.pos[0]
                        dy = target[1] - fruit.pos[1]
                        dist = (dx * dx + dy * dy) ** 0.5
                        if dist > 1:
                            pull = 200.0 / max(1.0, dist)
                            fruit.velocity[0] += dx * pull * 0.001
                            fruit.velocity[1] += dy * pull * 0.001

        self.active = [fruit for fruit in self.active if fruit.alive]
        self.particle_manager.update(dt)

    def draw(self, surface):
        for fruit in self.active:
            fruit.draw(surface, font=self.engine.font_small)
        self.particle_manager.draw(surface)

    def spawn_fruit(self):
        x = random.randint(self.SPAWN_SIDE_PADDING, self.engine.width - self.SPAWN_SIDE_PADDING)
        speed = random.uniform(-160, -320)
        fruit_type = random.choice(self.FRUIT_TYPES)
        radius = random.randint(42, 68)
        if random.random() < 0.12:
            fruit = Fruit(
                name="Bomb",
                pos=[x, self.engine.height + radius + 20],
                velocity=[random.uniform(-70, 70), speed * 1.1],
                radius=38,
                color=(50, 50, 50),
                score=0,
                rotation=random.uniform(-140, 140),
                spin=random.uniform(-120, 120),
                is_bomb=True,
            )
        else:
            fruit = Fruit(
                name=fruit_type[0],
                pos=[x, self.engine.height + radius + 20],
                velocity=[random.uniform(-80, 80), speed],
                radius=radius,
                color=fruit_type[1],
                score=fruit_type[2],
                rotation=random.uniform(-90, 90),
                spin=random.uniform(-120, 120),
            )

        if hasattr(self.engine, "assets"):
            fruit.image_surface = self.engine.assets.get_image(fruit.name, size=(fruit.radius * 2, fruit.radius * 2))

        self.active.append(fruit)

    def spawn_powerup(self):
        x = random.randint(self.SPAWN_SIDE_PADDING, self.engine.width - self.SPAWN_SIDE_PADDING)
        speed = random.uniform(-140, -240)
        kind = random.choice(["freeze", "double", "magnet", "frenzy"])
        fruit = Fruit(
            name=f"Powerup-{kind}",
            pos=[x, self.engine.height + 80],
            velocity=[random.uniform(-60, 60), speed],
            radius=36,
            color=(180, 220, 255),
            score=0,
            rotation=random.uniform(-45, 45),
            spin=random.uniform(-90, 90),
        )
        fruit.is_powerup = True
        fruit.powerup_kind = kind
        self.active.append(fruit)

    def slice_with_line(self, start, end, extra_radius: int = 14):
        sliced = 0
        for fruit in list(self.active):
            if not fruit.alive:
                continue
            if self._line_intersects_circle(start, end, fruit.pos, fruit.radius, extra_radius):
                fruit.alive = False
                sliced += 1
                self._on_slice(fruit)
        return sliced

    def _on_slice(self, fruit: Fruit):
        if fruit.is_bomb:
            self.engine.user_profile.coins = max(0, self.engine.user_profile.coins - 50)
            self.engine.user_profile.streak = 0
            self.engine.particles.spawn_explosion(fruit.pos, (255, 120, 0), 40)
            if hasattr(self.engine, "assets"):
                self.engine.assets.play_sound("bomb")
        else:
            self.combo += 1
            reward = fruit.score + int(self.combo * 2)
            self.engine.user_profile.award_coins(reward)
            self.engine.user_profile.award_xp(int(reward * 0.25))
            if reward > self.engine.user_profile.high_score:
                self.engine.user_profile.high_score = reward
            self.particle_manager.spawn_splash(fruit.pos, fruit.color)
            self.engine.particles.spawn_spark(fruit.pos, fruit.color)
            if hasattr(self.engine, "assets"):
                self.engine.assets.play_sound("slice")
                if self.combo > 1:
                    self.engine.assets.play_sound("combo")

        # handle powerups
        if getattr(fruit, "is_powerup", False):
            kind = getattr(fruit, "powerup_kind", None)
            if kind and hasattr(self.engine, "powerups"):
                # Activate powerup using the PowerupManager
                powerup_type_map = {
                    "freeze": PowerupType.FREEZE_TIME,
                    "double": PowerupType.DOUBLE_SCORE,
                    "magnet": PowerupType.MAGNET_FRUITS,
                    "frenzy": PowerupType.FRENZY_MODE,
                }
                if kind in powerup_type_map:
                    self.engine.powerups.activate_powerup(powerup_type_map[kind])
                
                # Play powerup sound
                if hasattr(self.engine, "sound_manager"):
                    try:
                        self.engine.sound_manager.play_powerup()
                    except Exception:
                        pass

    def _line_intersects_circle(self, a, b, center, radius, extra_radius: int = 14):
        ax, ay = a
        bx, by = b
        cx, cy = center
        lab = math.hypot(bx - ax, by - ay)
        if lab == 0:
            dist_point = math.hypot(cx - ax, cy - ay)
            return dist_point <= radius + extra_radius
        dx = (bx - ax) / lab
        dy = (by - ay) / lab
        t = dx * (cx - ax) + dy * (cy - ay)
        t = max(0, min(lab, t))
        ex = ax + t * dx
        ey = ay + t * dy
        dist = math.hypot(cx - ex, cy - ey)
        return dist <= radius + extra_radius
