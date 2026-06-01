from dataclasses import dataclass
from typing import List


@dataclass
class Blade:
    name: str
    color: tuple
    glow_color: tuple
    cost: int
    description: str
    effect_name: str


class BladeStore:
    def __init__(self):
        self.blades = self._create_blades()

    def _create_blades(self) -> List[Blade]:
        return [
            Blade("Ninja Katana", (255, 255, 255), (120, 180, 255), 0, "Silent razor edge.", "neon"),
            Blade("Neon Blade", (0, 255, 255), (40, 255, 255), 150, "Cyber glow with rapid trail.", "neon"),
            Blade("Fire Sword", (255, 120, 20), (255, 70, 20), 250, "Flaming energy sword.", "fire"),
            Blade("Ice Katana", (150, 240, 255), (200, 255, 255), 250, "Frosted edge with ice shards.", "ice"),
            Blade("Dragon Blade", (255, 80, 180), (255, 255, 90), 350, "Explosive draconic power.", "dragon"),
            Blade("Thunder Blade", (175, 210, 255), (250, 240, 90), 300, "Lightning charges every swing.", "lightning"),
            Blade("Galaxy Sword", (140, 90, 255), (90, 220, 255), 300, "Starfield slashes through air.", "galaxy"),
            Blade("Cyberpunk Blade", (255, 0, 255), (120, 0, 255), 180, "Digital energy blade.", "cyber"),
            Blade("Shadow Dagger", (40, 40, 40), (220, 40, 255), 200, "Dark stealth slash.", "shadow"),
            Blade("Golden Knife", (255, 215, 0), (255, 240, 110), 400, "Premium legendary weapon.", "gold"),
        ]

    def list_blades(self):
        return self.blades

    def get_blade(self, name: str) -> Blade | None:
        for blade in self.blades:
            if blade.name == name:
                return blade
        return None

    def get_purchase_price(self, name: str) -> int:
        blade = self.get_blade(name)
        return blade.cost if blade else 0
