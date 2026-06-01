import random


class Particle:
    def __init__(self, pos, velocity, color, radius, life):
        self.pos = list(pos)
        self.velocity = list(velocity)
        self.color = color
        self.radius = radius
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.life -= dt
        self.pos[0] += self.velocity[0] * dt
        self.pos[1] += self.velocity[1] * dt
        self.velocity[1] += 300 * dt

    def draw(self, surface):
        import pygame

        if self.life > 0:
            alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
            color = (*self.color[:3], alpha) if len(self.color) >= 3 else self.color
            surface_particle = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface_particle, color, (self.radius, self.radius), self.radius)
            surface.blit(surface_particle, (self.pos[0] - self.radius, self.pos[1] - self.radius))


class ParticleManager:
    def __init__(self):
        self.particles = []

    def spawn_splash(self, pos, color):
        for _ in range(22):
            velocity = [random.uniform(-220, 220), random.uniform(-280, -80)]
            radius = random.randint(3, 6)
            life = random.uniform(0.4, 0.85)
            self.particles.append(Particle(pos, velocity, color, radius, life))

    def spawn_explosion(self, pos, color, count=24):
        for _ in range(count):
            velocity = [random.uniform(-280, 280), random.uniform(-280, 280)]
            radius = random.randint(4, 8)
            life = random.uniform(0.6, 1.1)
            self.particles.append(Particle(pos, velocity, color, radius, life))

    def spawn_spark(self, pos, color):
        for _ in range(12):
            velocity = [random.uniform(-120, 120), random.uniform(-180, 80)]
            radius = random.randint(2, 4)
            life = random.uniform(0.25, 0.7)
            self.particles.append(Particle(pos, velocity, color, radius, life))

    def update(self, dt):
        for particle in self.particles:
            particle.update(dt)
        self.particles = [particle for particle in self.particles if particle.life > 0]

    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)
