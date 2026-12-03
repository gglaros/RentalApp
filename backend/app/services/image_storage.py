import io
import logging
import os
import uuid
import warnings
from dataclasses import dataclass

from flask import current_app
from PIL import Image, ImageOps, UnidentifiedImageError

from app.common.exceptions import BadRequestError
from app.config import settings

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
MAX_IMAGES_PER_PROPERTY = 10
PUBLIC_PREFIX = "uploads/properties"

_FORMATS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}
_MAX_PIXELS = 40_000_000

Image.MAX_IMAGE_PIXELS = _MAX_PIXELS


@dataclass(frozen=True)
class PreparedImage:
    data: bytes
    ext: str


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _upload_folder() -> str:
    folder = current_app.config["PROPERTY_UPLOAD_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    return folder


def _invalid(filename: str) -> BadRequestError:
    allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
    return BadRequestError(f"Invalid image type: {filename}. Allowed: {allowed}")


def _prepare(storage) -> PreparedImage:
    if not allowed_file(storage.filename):
        raise _invalid(storage.filename)

    max_bytes = settings.MAX_IMAGE_MB * 1024 * 1024
    raw = storage.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise BadRequestError(f"{storage.filename} is larger than {settings.MAX_IMAGE_MB}MB")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as probe:
                probe.verify()
            img = Image.open(io.BytesIO(raw))
            img.load()
    except (
        UnidentifiedImageError,
        OSError,
        SyntaxError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):
        raise _invalid(storage.filename)

    fmt = img.format
    if fmt not in _FORMATS:
        raise _invalid(storage.filename)

    img = ImageOps.exif_transpose(img)
    img.thumbnail((settings.MAX_IMAGE_SIDE, settings.MAX_IMAGE_SIDE))

    out = io.BytesIO()
    if fmt == "JPEG":
        img.convert("RGB").save(out, "JPEG", quality=85, optimize=True)
    elif fmt == "WEBP":
        img.save(out, "WEBP", quality=85)
    else:
        img.save(out, "PNG", optimize=True)
    return PreparedImage(data=out.getvalue(), ext=_FORMATS[fmt])


def validate_files(files) -> list[PreparedImage]:
    return [_prepare(f) for f in files if f and f.filename]


def save_files(images: list[PreparedImage]) -> list[str]:
    folder = _upload_folder()
    saved = []
    try:
        for image in images:
            filename = f"{uuid.uuid4().hex}.{image.ext}"
            with open(os.path.join(folder, filename), "wb") as fh:
                fh.write(image.data)
            saved.append(f"{PUBLIC_PREFIX}/{filename}")
    except Exception:
        delete_files(saved)
        raise
    return saved


def delete_files(paths) -> None:
    folder = current_app.config["PROPERTY_UPLOAD_FOLDER"]
    for path in paths:
        if not path:
            continue
        full = os.path.join(folder, os.path.basename(path))
        try:
            if os.path.isfile(full):
                os.remove(full)
        except OSError as e:
            logger.warning("Could not delete image %s: %s", full, e)
