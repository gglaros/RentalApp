import io
import os

from PIL import Image

from app.config import settings


def image_bytes(fmt="PNG", size=(40, 30), exif=None) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", size, (200, 120, 50))
    kwargs = {"exif": exif} if exif is not None else {}
    img.save(buf, fmt, **kwargs)
    return buf.getvalue()


def image(name="photo.jpg", fmt=None, **kwargs):
    if fmt is None:
        fmt = "PNG" if name.lower().endswith(".png") else "JPEG"
    return (io.BytesIO(image_bytes(fmt, **kwargs)), name)


def uploads():
    return os.listdir(settings.UPLOAD_FOLDER)
