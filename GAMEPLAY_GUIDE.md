# 🎮 FRUIT X ARENA - Modern Fruit Ninja Game Setup & Gameplay Guide

## ⚡ Quick Start

```bash
cd Fruit_X_Arena.py
python fruit_x_arena.py
```

---

## 📁 Asset File Placement

### 🍎 Game Images (Place in `fruits/` directory)

```
fruits/
├── apple.png           (Apple fruit image)
├── banana.png          (Banana fruit image)
├── orange.png          (Orange fruit image)
├── watermelon.png      (Watermelon fruit image)
├── pineapple.png       (Pineapple fruit image)
└── bomb.png            (Bomb sprite)
```

**Recommended Sizes:** 96×96 px to 128×128 px (PNG with transparency)

### 🎵 Sound Effects (Place in `sounds/` directory)

```
sounds/
├── slice.mp3           (Fruit slicing sound - 0.2-0.5s duration)
├── bomb.mp3            (Bomb explosion sound - 0.3-0.6s duration)
├── combo.mp3           (Combo achieved sound - 0.3-0.5s duration)
├── powerup.mp3         (Powerup collected sound - 0.2-0.4s duration)
├── gameover.mp3        (Game over sound - 0.5-1s duration)
└── background.mp3      (Background music - loops continuously)
```

**Format:** MP3, 44.1kHz or 48kHz

### 🌅 Background Images (Place in `assets/images/` directory)

```
assets/images/
├── background.jpg      (Gameplay background - 1280×720 px)
├── menu_background.jpg (Menu background - 1280×720 px)
└── (Optional: splash.png, overlay images)
```

### 🎯 Application Icon (Place in `assets/icons/` directory)

```
assets/icons/
└── game_icon.png       (Window icon - 256×256 px or larger)
```

---

## 🎮 Gameplay Features

### Core Mechanics

**1. Hand Tracking**
   - Uses your webcam and MediaPipe hand detection
   - Your index finger becomes a glowing neon blade
   - Slice fruits by swiping across them
   - Blade leaves a bright cyan trail

**2. Fruit System**
   - Fruits spawn continuously from the bottom
   - Move upward with smooth physics
   - Random X positions, varying speeds
   - Multiple fruits on screen simultaneously
   - Types: Apple, Orange, Banana, Watermelon, Pineapple, Bomb

**3. Scoring**
   - Base score: 100 points per fruit
   - Combo multiplier: Each consecutive fruit adds 2× bonus
   - Powerup multiplier: 2× with Double Score powerup
   - Frenzy Mode: 1.5× score multiplier
   - Bomb hit: -50 coins, combo reset

### Visual Effects

**Implemented:**
- ✅ Glowing neon sword trail behind finger
- ✅ Fruit juice splash particles on hit
- ✅ Colorful fruit explosion effects
- ✅ Combo glow effect (pulses at finger position)
- ✅ Floating score text (+100, +50, etc.)
- ✅ Screen shake on high combos (5+)
- ✅ Lightning effect around blade trail
- ✅ Transparent webcam overlay (80% opacity)
- ✅ Smooth fruit animations

### UI/UX

**In-Game Display:**
- Large score display (top-left)
- Best score tracker (center-top)
- Combo counter with color emphasis (top-right)
- Lives indicator with hearts (top-right)
- Timer display (center)
- Active powerups list (top-left, below score)
- Pause button (top-right, accessible anytime)
- Blade type display (bottom-left)

**Pause Menu:**
- Semi-transparent overlay
- Press SPACE or click PAUSE button to toggle
- "Press SPACE to Resume" prompt

**Game Over Screen:**
- Final score display
- Best combo achieved
- Time survived
- ESC to return to Dashboard

### Powerup System

**4 Powerup Types** (spawn randomly at 8% rate):

1. **Freeze Time** (5 seconds)
   - Slows fruit movement to 20% speed
   - Color: Cyan glow
   - Useful for precision slicing

2. **Double Score** (8 seconds)
   - Multiplies score by 2×
   - Color: Gold glow
   - Stacks with Frenzy Mode

3. **Magnet Fruits** (10 seconds)
   - Fruits gently pulled toward your hand
   - Color: Purple glow
   - Easier combo building

4. **Frenzy Mode** (6 seconds)
   - 1.8× spawn rate (fruits appear faster)
   - 1.5× score multiplier
   - Color: Red glow
   - High skill, high reward

### Audio System

**Sound Design:**
- ✅ Background music loops during gameplay (60% volume)
- ✅ Slice sound on fruit cut
- ✅ Bomb sound on bomb hit
- ✅ Combo sound on combo streak
- ✅ Powerup sound on collection
- ✅ Game over sound on end
- ✅ Graceful audio fallback (no crash if files missing)

**Volume Control:**
- Default: 70%
- Mute in Settings (future implementation)

---

## 🕹️ Game Controls

| Control | Action |
|---------|--------|
| **Hand Movement** | Move hand to position blade |
| **Swipe/Slash** | Cut fruits by crossing your finger over them |
| **SPACE** | Pause/Resume game |
| **ESC** | End game, return to dashboard |
| **Click PAUSE** | Pause button in top-right |

### Hand Tracking Tips

- **Optimal Distance:** 1-2 meters from camera
- **Lighting:** Well-lit room recommended
- **Blade Angle:** Any angle works, swiping motion triggers cut
- **Speed:** Faster swipes = better effect
- **Detection Noise:** System filters out jitter automatically

---

## 🎯 Scoring Breakdown

```
Base Fruit Score: 100 points
  + Combo Bonus: combo_count × 2 points
  × Powerup Multiplier: 1.0 - 2.0×
  × Frenzy Multiplier: 1.5× (if active)
  = Final Score

Example:
  - Slice 5th fruit in combo (no powerups)
  - Base: 100 + (5 × 2) = 110 points
  - With Double Score: 110 × 2 = 220 points
  - With Frenzy Mode: 220 × 1.5 = 330 points
```

---

## 🏆 Game Progression

**Starting State:**
- 3 Lives
- 0 Score
- 0 Combo
- 0 XP

**Game Over Condition:**
- Lives reach 0 (lose 1 life per bomb hit)

**Rewards:**
- XP gained: score / 4
- Coins earned: score / 10
- High score saved to profile
- Leaderboard submitted

---

## 🔧 Customization Guide

### Adjust Difficulty

**Easy Mode (in modern_gameplay.py):**
```python
self.lives = 5  # More lives
spawn_interval = 1.2  # Slower fruit spawn
```

**Hard Mode:**
```python
self.lives = 1  # One life
spawn_interval = 0.4  # Faster spawn
```

### Adjust Scoring

Edit `engine/fruit_manager.py`:
```python
FRUIT_TYPES = [
    ("Apple", (235, 50, 80), 150),  # Increase base score
    ...
]
```

### Adjust Physics

Edit `engine/fruit_manager.py`, `spawn_fruit()` method:
```python
speed = random.uniform(-160, -400)  # Adjust vertical speed
velocity=[random.uniform(-120, 120), speed]  # Adjust horizontal drift
```

---

## 📊 File Structure

```
Fruit_X_Arena.py/
├── engine/
│   ├── game_engine.py          # Main game loop
│   ├── modern_gameplay.py       # Modern game screen with effects
│   ├── fruit_manager.py         # Fruit physics & spawning
│   ├── asset_manager.py         # Image/asset loading
│   ├── powerup_system.py        # Powerup effects manager
│   ├── effects_modern.py        # Floating text, screen shake, etc.
│   ├── scene_manager.py         # Scene/screen management
│   ├── blades.py                # Blade definitions
│   ├── leaderboard.py           # Score tracking
│   └── __init__.py
├── webcam/
│   ├── hand_tracker.py          # MediaPipe hand detection
│   └── __init__.py
├── ui/screens/
│   ├── screen_manager.py        # All UI screens (menus, gameplay)
│   └── __init__.py
├── effects/
│   ├── particle_system.py       # Particle effects (splash, spark)
│   └── __init__.py
├── sounds/
│   ├── sound_manager.py         # Audio playback
│   ├── (place .mp3 files here)
│   └── __init__.py
├── auth/
│   ├── database.py              # User database
│   ├── user.py                  # User profile
│   └── __init__.py
├── database/
│   ├── game_data.db             # SQLite database (auto-created)
│   └── schema.sql
├── fruits/
│   └── (place .png files here)
├── assets/
│   ├── images/
│   │   └── (place .jpg files here)
│   └── icons/
│       └── (place .png files here)
├── fruit_x_arena.py             # Entry point
└── requirements.txt             # Dependencies
```

---

## 🚀 Performance Optimization

**For Smooth 60 FPS:**
1. Reduce particle count if lagging
2. Close background apps
3. Good lighting for hand tracking
4. Update GPU drivers
5. Run in fullscreen mode

**Hand Tracking Optimization:**
- Adjust webcam resolution in `hand_tracker.py`
- Reduce detection confidence threshold for faster detection
- Increase confidence for accuracy

---

## 🐛 Troubleshooting

### Webcam Not Detected
- Check camera permissions
- Restart application
- Try different camera index in `hand_tracker.py`

### Hand Not Tracking
- Improve lighting
- Move closer to camera (1-2m)
- Extend both hand upward initially

### Assets Not Loading
- Verify file names match exactly (case-sensitive on Linux/Mac)
- Ensure PNG/JPG files are valid image formats
- Check MP3 files are valid audio format

### Low FPS
- Close other applications
- Reduce particle count
- Lower resolution settings
- Update pygame library

---

## 📦 Dependencies

Installed via `requirements.txt`:
```
pygame==2.2.1
opencv-python==4.8.1.78
mediapipe==0.10.8
Pillow==10.0.1
```

---

## 🎨 Color Scheme

**UI Colors:**
- Primary: Cyan `(0, 255, 220)`
- Secondary: Gold `(255, 200, 50)`
- Accent: Neon Blue `(100, 200, 255)`
- Danger: Red `(255, 100, 100)`
- Success: Green `(100, 255, 100)`

**Blade Trail:** Cyan with glow effect
**Background:** Dark `(2, 4, 14)` with webcam overlay
**Powerup Glows:** Color-coded by type

---

## 🎯 Next Steps

1. **Place asset files** in correct directories
2. **Run the game** with `python fruit_x_arena.py`
3. **Create account** via signup screen
4. **Play!** Click "Play" on dashboard
5. **Customize** difficulty/scoring as needed

---

## 📝 Notes

- All assets have safe fallback placeholders
- Game won't crash if assets are missing
- Powerups are **optional visual enhancements**
- Hand tracking improves with practice
- Best scores persist in database

Enjoy your modern Fruit Ninja experience! 🎮⚔️
