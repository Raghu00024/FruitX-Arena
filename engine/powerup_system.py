import random
import time
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional


class PowerupType(Enum):
    """Powerup types in the game."""
    FREEZE_TIME = "Freeze Time"
    DOUBLE_SCORE = "Double Score"
    MAGNET_FRUITS = "Magnet Fruits"
    FRENZY_MODE = "Frenzy Mode"


@dataclass
class Powerup:
    """Represents an active powerup effect."""
    type: PowerupType
    start_time: float
    duration: float
    
    def is_active(self, current_time: float) -> bool:
        return (current_time - self.start_time) < self.duration
    
    def remaining_time(self, current_time: float) -> float:
        return max(0, self.duration - (current_time - self.start_time))


class PowerupManager:
    """Manages active powerup effects in the game."""
    
    POWERUP_COLORS = {
        PowerupType.FREEZE_TIME: (100, 200, 255),      # Cyan
        PowerupType.DOUBLE_SCORE: (255, 200, 50),      # Gold
        PowerupType.MAGNET_FRUITS: (200, 100, 255),    # Purple
        PowerupType.FRENZY_MODE: (255, 100, 100),      # Red
    }
    
    POWERUP_DURATIONS = {
        PowerupType.FREEZE_TIME: 5.0,
        PowerupType.DOUBLE_SCORE: 8.0,
        PowerupType.MAGNET_FRUITS: 10.0,
        PowerupType.FRENZY_MODE: 6.0,
    }
    
    def __init__(self):
        self.active_powerups: List[Powerup] = []
        self.current_time = 0.0
    
    def activate_powerup(self, powerup_type: PowerupType) -> None:
        """Activate a powerup effect."""
        duration = self.POWERUP_DURATIONS.get(powerup_type, 5.0)
        powerup = Powerup(
            type=powerup_type,
            start_time=self.current_time,
            duration=duration
        )
        self.active_powerups.append(powerup)
    
    def update(self, dt: float) -> None:
        """Update powerup states."""
        self.current_time += dt
        self.active_powerups = [
            p for p in self.active_powerups
            if p.is_active(self.current_time)
        ]
    
    def has_powerup(self, powerup_type: PowerupType) -> bool:
        """Check if a specific powerup is currently active."""
        return any(p.type == powerup_type for p in self.active_powerups)
    
    def get_score_multiplier(self) -> float:
        """Get the current score multiplier from active powerups."""
        multiplier = 1.0
        if self.has_powerup(PowerupType.DOUBLE_SCORE):
            multiplier *= 2.0
        if self.has_powerup(PowerupType.FRENZY_MODE):
            multiplier *= 1.5
        return multiplier
    
    def get_spawn_rate_multiplier(self) -> float:
        """Get fruit spawn rate multiplier from powerups."""
        multiplier = 1.0
        if self.has_powerup(PowerupType.FRENZY_MODE):
            multiplier *= 1.8
        return multiplier
    
    def is_time_frozen(self) -> bool:
        """Check if time freeze is active."""
        return self.has_powerup(PowerupType.FREEZE_TIME)
    
    def is_magnet_active(self) -> bool:
        """Check if magnet is active."""
        return self.has_powerup(PowerupType.MAGNET_FRUITS)
    
    def get_color(self, powerup_type: PowerupType) -> tuple:
        """Get the color associated with a powerup."""
        return self.POWERUP_COLORS.get(powerup_type, (255, 255, 255))
