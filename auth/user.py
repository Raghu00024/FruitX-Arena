from dataclasses import dataclass, field
from typing import List


@dataclass
class UserProfile:
    user_id: int
    username: str
    coins: int = 250
    xp: int = 0
    level: int = 1
    high_score: int = 0
    selected_blade: str = "Neon Blade"
    blade_inventory: List[str] = field(default_factory=lambda: ["Neon Blade", "Cyberpunk Blade"])
    achievements: List[str] = field(default_factory=list)
    daily_reward_claimed: bool = False
    streak: int = 0
    games_played: int = 0
    last_played: str | None = None

    def award_coins(self, amount: int):
        self.coins += amount

    def award_xp(self, amount: int):
        self.xp += amount
        while self.xp >= self.level * 250:
            self.xp -= self.level * 250
            self.level += 1

    def unlock_blade(self, blade_name: str):
        if blade_name not in self.blade_inventory:
            self.blade_inventory.append(blade_name)

    def to_record(self):
        return {
            "username": self.username,
            "coins": self.coins,
            "xp": self.xp,
            "level": self.level,
            "high_score": self.high_score,
            "selected_blade": self.selected_blade,
            "blade_inventory": ",".join(self.blade_inventory),
            "achievements": ",".join(self.achievements),
            "daily_reward_claimed": int(self.daily_reward_claimed),
            "streak": self.streak,
        }
