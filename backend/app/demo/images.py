import io
import random

from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT = 1200, 800

_PALETTES = [
    ((255, 183, 120), (120, 160, 220), (236, 226, 208), (176, 84, 66)),
    ((150, 200, 255), (225, 240, 255), (245, 245, 240), (70, 90, 120)),
    ((255, 140, 120), (90, 70, 140), (230, 210, 190), (120, 60, 50)),
    ((170, 225, 210), (240, 250, 245), (250, 236, 210), (60, 110, 100)),
    ((255, 214, 150), (255, 150, 120), (240, 230, 220), (90, 70, 70)),
]


def _gradient(top, bottom) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), top)
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        t = y / HEIGHT
        draw.line([(0, y), (WIDTH, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img


def _building(draw, rng, wall, roof, x, base, width, floors):
    floor_h = rng.randint(70, 95)
    top = base - floors * floor_h
    draw.rectangle([x, top, x + width, base], fill=wall)
    draw.polygon(
        [(x - 20, top), (x + width // 2, top - rng.randint(60, 110)), (x + width + 20, top)], fill=roof
    )
    cols = max(2, width // 90)
    for floor in range(floors):
        for c in range(cols):
            wx = x + 25 + c * ((width - 50) // cols)
            wy = top + 18 + floor * floor_h
            lit = rng.random() < 0.35
            draw.rectangle([wx, wy, wx + 45, wy + 45], fill=(255, 226, 150) if lit else (70, 100, 140))
            draw.line([wx + 22, wy, wx + 22, wy + 45], fill=wall, width=3)
    door_x = x + width // 2 - 25
    draw.rectangle([door_x, base - 90, door_x + 50, base], fill=roof)


def generate(seed: int) -> bytes:
    rng = random.Random(seed)
    sky_top, sky_bottom, wall, roof = _PALETTES[seed % len(_PALETTES)]
    img = _gradient(sky_top, sky_bottom)
    draw = ImageDraw.Draw(img)

    sun_x = rng.randint(150, WIDTH - 150)
    draw.ellipse([sun_x - 60, 90, sun_x + 60, 210], fill=(255, 245, 210))

    ground = HEIGHT - rng.randint(120, 170)
    draw.rectangle([0, ground, WIDTH, HEIGHT], fill=(110, 150, 95))

    for i in range(rng.randint(1, 3)):
        width = rng.randint(260, 420)
        x = 80 + i * (WIDTH // 3) + rng.randint(-30, 30)
        _building(draw, rng, wall, roof, x, ground, width, rng.randint(2, 4))

    for _ in range(rng.randint(3, 6)):
        tx = rng.randint(0, WIDTH)
        draw.ellipse([tx - 45, ground - 110, tx + 45, ground - 10], fill=(70, 120, 70))

    img = img.filter(ImageFilter.SMOOTH)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=82, optimize=True)
    return out.getvalue()
