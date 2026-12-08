"""Generate the optional sakura footer GIF and GitHub social-preview PNG.

Install dependency: python -m pip install pillow
Run from the repository root: python gen.py
"""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
random.seed(7)

PALETTE = ["#f9c6d6", "#f4a9c3", "#fde0ea", "#f7b7cd"]

def rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))

def gradient(width, height, top, bottom):
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line((0, y, width, y), fill=color)
    return image

def choose_font(size, italic=False, bold=False):
    candidates = []
    if bold:
        candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
    elif italic:
        candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"]
    else:
        candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    return ImageFont.load_default()

def petal(size, color):
    image = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((size * .45, size * .1, size * 1.55, size * 1.9), fill=color)
    draw.polygon([(size, size * 1.9), (size * .8, size * 1.35), (size * 1.2, size * 1.35)], fill=(0, 0, 0, 0))
    return image

def make_footer():
    width, height, frames_count = 800, 140, 32
    background = gradient(width, height, rgb("#fdeaf1"), rgb("#dcebf9"))
    font = choose_font(24, italic=True)
    frames = []
    pieces = [
        {"x": random.uniform(0, width), "y": random.uniform(-30, height), "size": random.choice([12, 16, 20, 24]),
         "speed": random.choice([1, 1, 2]), "phase": random.random(), "turn": random.choice([-2, -1, 1, 2])}
        for _ in range(15)
    ]
    for frame_no in range(frames_count):
        t = frame_no / frames_count
        frame = background.copy().convert("RGBA")
        draw = ImageDraw.Draw(frame)
        phrase = "Thanks for stopping by  ♪"
        bounds = draw.textbbox((0, 0), phrase, font=font)
        draw.text(((width - (bounds[2] - bounds[0])) / 2, 50), phrase, font=font, fill=rgb("#8a6b7e") + (255,))
        for item in pieces:
            x = item["x"] + math.sin(2 * math.pi * (t * item["speed"] + item["phase"])) * 16
            y = (item["y"] + t * item["speed"] * (height + 45)) % (height + 45) - 20
            sprite = petal(item["size"], rgb(random.choice(PALETTE)) + (230,))
            sprite = sprite.rotate(360 * t * item["turn"], resample=Image.Resampling.BICUBIC, expand=True)
            frame.alpha_composite(sprite, (int(x - sprite.width / 2), int(y - sprite.height / 2)))
        frames.append(frame.convert("RGB").quantize(colors=96))
    frames[0].save(ASSETS / "footer.gif", save_all=True, append_images=frames[1:], duration=90, loop=0, optimize=True)

def make_social_preview():
    width, height = 1280, 640
    image = gradient(width, height, rgb("#fdeaf1"), rgb("#dcebf9")).convert("RGBA")
    for _ in range(42):
        size = random.choice([16, 22, 28, 36])
        sprite = petal(size, rgb(random.choice(PALETTE)) + (190,))
        sprite = sprite.rotate(random.uniform(0, 360), resample=Image.Resampling.BICUBIC, expand=True)
        image.alpha_composite(sprite, (random.randint(0, width - sprite.width), random.randint(0, height - 150 - sprite.height)))
    draw = ImageDraw.Draw(image)
    title_font = choose_font(86, italic=True, bold=True)
    sub_font = choose_font(36, italic=True)
    small_font = choose_font(28)
    draw.text((90, 225), "Abilkaiyr Akzhigitov", font=title_font, fill=rgb("#5b4a6b"))
    draw.text((96, 340), "Information Systems · KBTU  ♪", font=sub_font, fill=rgb("#e58fae"))
    draw.text((96, 420), "A score still being written", font=small_font, fill=rgb("#7a6a8c"))
    for i in range(32):
        draw.rectangle((i * 40, 560, i * 40 + 40, 640), fill="#fffafc", outline=rgb("#e8c9d4"))
    for i in range(31):
        if i % 7 in (0, 1, 3, 4, 5):
            draw.rounded_rectangle((i * 40 + 28, 560, i * 40 + 52, 610), 4, fill=rgb("#5b4a6b"))
    image.convert("RGB").save(ASSETS / "social-preview.png", optimize=True)

if __name__ == "__main__":
    make_footer()
    make_social_preview()
    print("Generated assets/footer.gif and assets/social-preview.png")
