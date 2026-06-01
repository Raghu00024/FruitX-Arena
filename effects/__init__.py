"""Effects package helpers.

Provides a simple EffectsManager wrapper around the particle system
for spawn helpers (splash, explosion, combo popups and game-over).
"""
from .particle_system import ParticleManager


class EffectsManager:
	def __init__(self):
		self.particles = ParticleManager()
		self.popups = []
		self.shake = 0.0
		self.neon_trails = []

	def spawn_splash(self, pos, color):
		self.particles.spawn_splash(pos, color)

	def spawn_explosion(self, pos, color, count=24):
		self.particles.spawn_explosion(pos, color, count)

	def spawn_spark(self, pos, color):
		self.particles.spawn_spark(pos, color)

	def popup_score(self, pos, text, color=(255, 255, 255), life=1.2):
		self.popups.append({"pos": list(pos), "text": str(text), "color": color, "life": life, "max_life": life})

	def game_over_effect(self, pos):
		# big explosion + sparks
		self.spawn_explosion(pos, (255, 80, 80), count=60)
		self.spawn_spark(pos, (255, 220, 60))
		self.shake = max(self.shake, 18.0)

	def add_neon_trail(self, points, color=(40, 200, 255)):
		# store short trail segments for glow rendering
		self.neon_trails.append({"points": list(points), "color": color, "life": 0.14, "max_life": 0.14})

	def update(self, dt):
		self.particles.update(dt)
		new = []
		for p in self.popups:
			p["life"] -= dt
			p["pos"][1] -= 40 * dt
			if p["life"] > 0:
				new.append(p)
		self.popups = new
		# update neon trails
		nt = []
		for t in self.neon_trails:
			t["life"] -= dt
			if t["life"] > 0:
				nt.append(t)
		self.neon_trails = nt
		# decay screen shake
		if self.shake > 0:
			self.shake = max(0.0, self.shake - 80.0 * dt)

	def draw(self, surface, font=None):
		import pygame
		self.particles.draw(surface)
		if font is None:
			import pygame

			font = pygame.font.SysFont("Segoe UI", 28)
		for p in self.popups:
			alpha = max(0, min(255, int(255 * (p["life"] / p["max_life"]))))
			text_surf = font.render(p["text"], True, p["color"])
			# apply alpha
			surf = text_surf.copy()
			try:
				surf.set_alpha(alpha)
			except Exception:
				pass
			surface.blit(surf, (int(p["pos"][0] - text_surf.get_width() / 2), int(p["pos"][1] - text_surf.get_height() / 2)))

		# draw neon trails with layered glow
		for t in self.neon_trails:
			pts = t["points"]
			if len(pts) < 2:
				continue
			col = t["color"]
			alpha = max(0, min(255, int(255 * (t["life"] / t["max_life"]))))
			# outer glow
			for w, a in [(20, int(alpha * 0.08)), (12, int(alpha * 0.18)), (6, int(alpha * 0.45)), (3, alpha)]:
				s = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
				clr = (*col[:3], a)
				for i in range(1, len(pts)):
					pygame.draw.line(s, clr, pts[i - 1], pts[i], w)
				surface.blit(s, (0, 0))


__all__ = ["ParticleManager", "EffectsManager"]
