import io

from PIL import Image

from app.config import settings
from app.tests.helpers import image, image_bytes, uploads


def _upload(client, headers, prop_id, files):
    return client.post(
        f"/api/v1/properties/{prop_id}/images",
        data={"images": files},
        headers=headers,
        content_type="multipart/form-data",
    )


def _saved_image():
    path = f"{settings.UPLOAD_FOLDER}/{uploads()[0]}"
    return Image.open(path)


def test_fake_image_is_rejected(client, users, create_property):
    h = users["h"]["owner"]
    prop = create_property(h)
    r = _upload(client, h, prop["id"], [(io.BytesIO(b"<script>alert(1)</script>"), "evil.jpg")])
    assert r.status_code == 400
    assert uploads() == []


def test_gif_renamed_to_jpg_is_rejected(client, users, create_property):
    h = users["h"]["owner"]
    prop = create_property(h)
    r = _upload(client, h, prop["id"], [(io.BytesIO(image_bytes("GIF")), "anim.jpg")])
    assert r.status_code == 400


def test_too_large_file_is_rejected(client, users, create_property):
    h = users["h"]["owner"]
    prop = create_property(h)
    big = b"\xff\xd8" + b"0" * (settings.MAX_IMAGE_MB * 1024 * 1024 + 10)
    r = _upload(client, h, prop["id"], [(io.BytesIO(big), "big.jpg")])
    assert r.status_code == 400
    assert f"{settings.MAX_IMAGE_MB}MB" in r.get_json()["error"]


def test_exif_is_stripped(client, users, create_property):
    h = users["h"]["owner"]
    prop = create_property(h)
    exif = Image.Exif()
    exif[0x010F] = "SecretPhoneMaker"
    r = _upload(client, h, prop["id"], [image("gps.jpg", exif=exif.tobytes())])
    assert r.status_code == 201
    assert "SecretPhoneMaker" not in str(dict(_saved_image().getexif()))


def test_big_image_is_resized(client, users, create_property):
    h = users["h"]["owner"]
    prop = create_property(h)
    r = _upload(client, h, prop["id"], [image("huge.png", size=(4000, 1000))])
    assert r.status_code == 201
    assert max(_saved_image().size) == settings.MAX_IMAGE_SIDE


def test_extension_follows_real_format(client, users, create_property):
    h = users["h"]["owner"]
    prop = create_property(h)
    r = _upload(client, h, prop["id"], [image("really-png.jpg", fmt="PNG")])
    assert r.status_code == 201
    assert uploads()[0].endswith(".png")
