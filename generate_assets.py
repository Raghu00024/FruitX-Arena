import os
from PIL import Image, ImageDraw, ImageFont

os.makedirs('assets/icons', exist_ok=True)
os.makedirs('assets/images', exist_ok=True)

icon = Image.new('RGB', (256, 256), (10, 12, 30))
draw = ImageDraw.Draw(icon)
for y in range(256):
    for x in range(256):
        r = min(255, 20 + (x + y) // 3)
        g = min(255, 40 + (x - y + 256) // 4)
        b = min(255, 120 + (y - x + 256) // 5)
        draw.point((x, y), fill=(r, g, b))

try:
    font_large = ImageFont.truetype('arial.ttf', 96)
    font_small = ImageFont.truetype('arial.ttf', 32)
except Exception:
    font_large = ImageFont.load_default()
    font_small = ImageFont.load_default()

draw.text((32, 72), 'FXA', font=font_large, fill=(255, 255, 255))
draw.text((32, 20), '⚔️', font=font_small, fill=(255, 220, 80))
icon.save('assets/icons/icon.png')

w, h = 1280, 720
splash = Image.new('RGB', (w, h), (10, 12, 30))
draw = ImageDraw.Draw(splash)
for y in range(h):
    row_color = (min(80, 20 + y // 50), min(70, 12 + y // 60), min(120, 40 + y // 30))
    draw.line([(0, y), (w, y)], fill=row_color)

draw.ellipse((w // 2 - 320, h // 2 - 320, w // 2 + 320, h // 2 + 320), outline=(35, 160, 220), width=6)
draw.ellipse((w // 2 - 220, h // 2 - 220, w // 2 + 220, h // 2 + 220), outline=(255, 100, 190), width=4)
draw.text((160, 260), 'FRUIT X ARENA', font=font_large, fill=(255, 255, 255))
draw.text((170, 340), 'Real Hand. Real Blade. Real Action.', font=font_small, fill=(210, 240, 255))
splash.save('assets/images/splash.png')
print('Created assets/icons/icon.png and assets/images/splash.png')
