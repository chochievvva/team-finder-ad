import io
import random
import uuid
from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

AVATAR_COLORS = [
    "#4A6FA5",
    "#5B8C5A",
    "#8B5E83",
    "#C06C84",
    "#355C7D",
    "#6C5B7B",
    "#2A9D8F",
    "#E07A5F",
]


def generate_avatar(name: str) -> ContentFile:
    letter = name.strip()[0].upper() if name and name.strip() else "?"
    bg_color = random.choice(AVATAR_COLORS)

    size = (200, 200)
    image = Image.new("RGB", size, bg_color)
    draw = ImageDraw.Draw(image)

    font_path = settings.BASE_DIR / "static" / "fonts" / "Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"
    try:
        font = ImageFont.truetype(str(font_path), 96)
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), letter, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (size[0] - text_w) / 2 - bbox[0]
    y = (size[1] - text_h) / 2 - bbox[1]

    draw.text((x, y), letter, fill="white", font=font)

    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    filename = f"avatar_{uuid.uuid4()}.png"
    return ContentFile(buffer.getvalue(), name=filename)