import logging
import os
import secrets
from pathlib import Path

from sqlalchemy import delete
from werkzeug.security import generate_password_hash

from app.database.db.base import Base
from app.database.db.session import on_commit, on_rollback, session_scope
from app.database.models.enums import ApplicationStatus, ImageStatus, PropertyStatus
from app.database.models.ownerApplication import OwnerApplication
from app.database.models.property import Property
from app.database.models.propertyImage import PropertyImage
from app.database.models.tenantApplication import TenantApplication
from app.database.models.users import User
from app.demo.accounts import DEMO_ACCOUNTS, EXTRA_ACCOUNTS
from app.demo.images import generate
from app.services import image_storage

logger = logging.getLogger(__name__)

ASSETS_DIR = Path(__file__).resolve().parents[2] / "demo_assets"

OWNER, OWNER2 = DEMO_ACCOUNTS["OWNER"]["email"], EXTRA_ACCOUNTS[0]["email"]
TENANT, TENANT2 = DEMO_ACCOUNTS["TENANT"]["email"], EXTRA_ACCOUNTS[1]["email"]

PROPERTIES = [
    (
        OWNER,
        "Ermou 25, Athens",
        "3B",
        950,
        85,
        2008,
        "Bright 2-bedroom flat next to Syntagma, renovated kitchen, balcony with Acropolis view.",
        PropertyStatus.APPROVED,
    ),
    (
        OWNER,
        "Kifisias 120, Marousi",
        "A1",
        1250,
        110,
        2015,
        "Modern apartment near the metro, two bathrooms, private parking and storage room.",
        PropertyStatus.APPROVED,
    ),
    (
        OWNER,
        "Vasileos Georgiou 8, Thessaloniki",
        "5",
        700,
        60,
        1998,
        "Sea-view studio on the waterfront, fully furnished, ideal for students or young couples.",
        PropertyStatus.APPROVED,
    ),
    (
        OWNER,
        "Agiou Nikolaou 14, Chania",
        "2",
        820,
        72,
        2012,
        "Quiet flat in the old town, five minutes from the harbour, air-conditioning in every room.",
        PropertyStatus.PENDING,
    ),
    (
        OWNER2,
        "Patision 210, Athens",
        "4C",
        600,
        55,
        1985,
        "Affordable one-bedroom near Agios Nikolaos metro, recently painted, gas heating.",
        PropertyStatus.APPROVED,
    ),
    (
        OWNER2,
        "Andrea Papandreou 3, Heraklion",
        "1",
        1400,
        140,
        2019,
        "Family house with garden and barbecue, three bedrooms, close to schools and the beach.",
        PropertyStatus.APPROVED,
    ),
    (
        OWNER2,
        "Tsimiski 44, Thessaloniki",
        "6A",
        880,
        78,
        2005,
        "Top-floor apartment on the main shopping street, large veranda and solar water heater.",
        PropertyStatus.APPROVED,
    ),
    (
        OWNER2,
        "Poseidonos 52, Glyfada",
        "B",
        1800,
        125,
        2021,
        "Luxury flat by the sea, smart-home system, two parking spaces and a shared pool.",
        PropertyStatus.PENDING,
    ),
]

TENANT_APPLICATIONS = [
    (TENANT, "Ermou 25, Athens", ApplicationStatus.PENDING),
    (TENANT, "Patision 210, Athens", ApplicationStatus.APPROVED),
    (TENANT, "Tsimiski 44, Thessaloniki", ApplicationStatus.REJECTED),
    (TENANT2, "Ermou 25, Athens", ApplicationStatus.PENDING),
    (TENANT2, "Kifisias 120, Marousi", ApplicationStatus.PENDING),
]

IMAGES_PER_PROPERTY = 3


def _photo_sources() -> list[bytes]:
    if ASSETS_DIR.is_dir():
        files = sorted(
            p for p in ASSETS_DIR.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
        )
        if files:
            return [p.read_bytes() for p in files]
    return [generate(i) for i in range(len(PROPERTIES) * IMAGES_PER_PROPERTY)]


def _existing_uploads(folder: str) -> list[str]:
    if not os.path.isdir(folder):
        return []
    return [name for name in os.listdir(folder) if os.path.isfile(os.path.join(folder, name))]


def reset_database(session) -> None:
    for table in reversed(Base.metadata.sorted_tables):
        session.execute(delete(table))


def _save_photo(raw: bytes, name: str) -> str:
    class _Upload:
        filename = name

        def __init__(self, data):
            self._data = data

        def read(self, size=-1):
            return self._data if size < 0 else self._data[:size]

    prepared = image_storage.validate_files([_Upload(raw)])
    return image_storage.save_files(prepared)[0]


def seed(upload_folder: str, password: str | None = None) -> dict:
    password = password or secrets.token_urlsafe(24)
    photos = _photo_sources()
    old_files = _existing_uploads(upload_folder)
    new_files = []
    with session_scope() as session:
        reset_database(session)
        on_commit(lambda: image_storage.delete_files(old_files))
        on_rollback(lambda: image_storage.delete_files(new_files))

        users = {}
        for account in [*DEMO_ACCOUNTS.values(), *EXTRA_ACCOUNTS]:
            user = User(password_hash=generate_password_hash(password), **account)
            session.add(user)
            users[user.email] = user
        session.flush()

        props = {}
        for index, (owner, address, unit, price, sqft, year, description, status) in enumerate(PROPERTIES):
            prop = Property(
                owner_id=users[owner].id,
                address=address,
                unit_number=unit,
                price=price,
                square_feet=sqft,
                year_built=year,
                description=description,
                status=status,
            )
            session.add(prop)
            session.flush()
            props[address] = prop

            for position in range(IMAGES_PER_PROPERTY):
                raw = photos[(index * IMAGES_PER_PROPERTY + position) % len(photos)]
                path = _save_photo(raw, f"demo-{index}-{position}.jpg")
                new_files.append(path)
                pending = (
                    status == PropertyStatus.APPROVED
                    and index % 3 == 0
                    and position == IMAGES_PER_PROPERTY - 1
                )
                session.add(
                    PropertyImage(
                        property_id=prop.id,
                        path=path,
                        position=position,
                        status=(
                            ImageStatus.PENDING
                            if pending or status != PropertyStatus.APPROVED
                            else ImageStatus.APPROVED
                        ),
                    )
                )
            session.flush()
            session.refresh(prop)
            approved = [img for img in prop.images if img.status == ImageStatus.APPROVED]
            prop.image = approved[0].path if approved else None

            session.add(
                OwnerApplication(
                    owner_id=users[owner].id,
                    property_id=prop.id,
                    status=(
                        ApplicationStatus.APPROVED
                        if status == PropertyStatus.APPROVED
                        else ApplicationStatus.PENDING
                    ),
                )
            )

        for tenant, address, status in TENANT_APPLICATIONS:
            session.add(
                TenantApplication(tenant_id=users[tenant].id, property_id=props[address].id, status=status)
            )

        summary = {
            "users": len(users),
            "properties": len(props),
            "images": len(PROPERTIES) * IMAGES_PER_PROPERTY,
            "tenant_applications": len(TENANT_APPLICATIONS),
        }
    logger.warning("Demo data loaded: %s", summary)
    return summary
