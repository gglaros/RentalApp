import logging

from app.common.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.database.db.session import get_session, on_commit, on_rollback
from app.database.models.enums import ImageStatus, PropertyStatus
from app.database.models.property import Property
from app.database.models.users import Role, User
from app.repositories.properties_repository import PropertiesRepository
from app.repositories.property_images_repository import PropertyImagesRepository
from app.services import image_storage

logger = logging.getLogger(__name__)

_EDITABLE_FIELDS = {"address", "unit_number", "price", "description", "square_feet", "year_built"}


class PropertiesService:
    def __init__(self):
        self.session = get_session()
        self.repo = PropertiesRepository(self.session)
        self.images = PropertyImagesRepository(self.session)

    def create(self, owner: User, files=None, **data) -> Property:
        if owner.role != Role.OWNER:
            raise ForbiddenError("Only owners can create properties")

        existing = self.repo.find_by_address_and_unit(data["address"], data["unit_number"])
        if existing:
            if existing.owner_id == owner.id:
                raise ConflictError("You already own this property.")
            raise ConflictError("This property already exists and is owned by another user.")

        files = image_storage.validate_files(files or [])
        if len(files) > image_storage.MAX_IMAGES_PER_PROPERTY:
            raise BadRequestError(
                f"You can upload up to {image_storage.MAX_IMAGES_PER_PROPERTY} images per property"
            )

        fields = {k: v for k, v in data.items() if k in _EDITABLE_FIELDS}
        prop = self.repo.create(Property(**fields, owner_id=owner.id, status=PropertyStatus.PENDING))
        logger.info("Owner %s created property %s", owner.id, prop.id)

        if files:
            paths = image_storage.save_files(files)
            on_rollback(lambda: image_storage.delete_files(paths))
            for pos, path in enumerate(paths):
                self.images.add(prop.id, path, pos)
            self._sync_cover(prop)
        return prop

    def get(self, prop_id: int, viewer: User | None) -> Property:
        prop = self.repo.get(prop_id)
        is_owner = prop is not None and viewer is not None and prop.owner_id == viewer.id
        is_admin = viewer is not None and viewer.role == Role.ADMIN
        if not prop or (prop.status != PropertyStatus.APPROVED and not (is_owner or is_admin)):
            raise NotFoundError(f"Property {prop_id} not found")

        if is_owner:
            self._migrate_legacy_image(prop)
        return prop

    def get_public(self, prop_id: int) -> Property:
        return self.get(prop_id, viewer=None)

    def list_all(self, limit=50, offset=0) -> list[Property]:
        return self.repo.list_all(limit=limit, offset=offset)

    def search_approved(self, **filters) -> list[Property]:
        return self.repo.search_approved(**filters)

    def list_by_owner(self, owner_id: int, viewer: User, limit=50, offset=0) -> list[Property]:
        if owner_id != viewer.id and viewer.role != Role.ADMIN:
            raise ForbiddenError("You do not have permission to view these properties")
        return self.repo.list_by_owner(owner_id, limit=limit, offset=offset)

    def update(self, prop_id: int, owner: User, **fields) -> Property:
        prop = self.repo.get(prop_id)
        if not prop:
            raise NotFoundError(f"Property {prop_id} not found")
        if prop.owner_id != owner.id:
            raise ForbiddenError("You do not have permission to update this property")

        changes = {k: v for k, v in fields.items() if k in _EDITABLE_FIELDS and v is not None}
        new_address = changes.get("address", prop.address)
        new_unit = changes.get("unit_number", prop.unit_number)
        existing = self.repo.find_by_address_and_unit(new_address, new_unit)
        if existing and existing.id != prop.id:
            raise ConflictError("Another property with this address and unit number already exists")

        return self.repo.update(prop, **changes)

    def delete(self, prop_id: int, user: User) -> None:
        prop = self.repo.get(prop_id)
        if not prop:
            raise NotFoundError(f"Property {prop_id} not found")
        if prop.owner_id != user.id and user.role != Role.ADMIN:
            raise ForbiddenError("You do not have permission to delete this property")

        paths = {img.path for img in prop.images}
        if prop.image:
            paths.add(prop.image)

        self.repo.delete(prop)
        on_commit(lambda: image_storage.delete_files(paths))
        logger.info("User %s deleted property %s", user.id, prop_id)

    def _get_owned_property(self, prop_id: int, user) -> Property:
        prop = self.repo.get(prop_id)
        if not prop:
            raise NotFoundError(f"Property {prop_id} not found")
        if prop.owner_id != user.id and user.role != Role.ADMIN:
            raise ForbiddenError("You do not have permission to change the images of this property")
        self._migrate_legacy_image(prop)
        return prop

    def _migrate_legacy_image(self, prop: Property) -> None:
        if prop.image and not prop.images:
            self.images.add(prop.id, prop.image, 0, status=ImageStatus.APPROVED)
            self.session.refresh(prop)

    def _sync_cover(self, prop: Property) -> None:
        self.session.refresh(prop)
        for pos, img in enumerate(prop.images):
            img.position = pos
        approved = [img for img in prop.images if img.status == ImageStatus.APPROVED]
        prop.image = approved[0].path if approved else None
        self.session.flush()

    def add_images(self, prop_id: int, user, files) -> Property:
        prop = self._get_owned_property(prop_id, user)

        files = image_storage.validate_files(files or [])
        if not files:
            raise BadRequestError("No images were sent (use the field name 'images')")

        if len(prop.images) + len(files) > image_storage.MAX_IMAGES_PER_PROPERTY:
            raise BadRequestError(
                f"A property can have up to {image_storage.MAX_IMAGES_PER_PROPERTY} images "
                f"(it already has {len(prop.images)})"
            )

        paths = image_storage.save_files(files)
        on_rollback(lambda: image_storage.delete_files(paths))
        start = len(prop.images)
        for i, path in enumerate(paths):
            self.images.add(prop.id, path, start + i)
        self._sync_cover(prop)
        return prop

    def delete_image(self, prop_id: int, image_id: int, user) -> Property:
        prop = self._get_owned_property(prop_id, user)
        img = self.images.get(image_id)
        if not img or img.property_id != prop.id:
            raise NotFoundError(f"Image {image_id} not found for property {prop_id}")

        path = img.path
        self.images.delete(img)
        self._sync_cover(prop)
        on_commit(lambda: image_storage.delete_files([path]))
        return prop

    def set_cover(self, prop_id: int, image_id: int, user) -> Property:
        prop = self._get_owned_property(prop_id, user)
        img = self.images.get(image_id)
        if not img or img.property_id != prop.id:
            raise NotFoundError(f"Image {image_id} not found for property {prop_id}")
        if img.status != ImageStatus.APPROVED:
            raise BadRequestError("Only approved photos can be the cover photo")

        others = [i for i in prop.images if i.id != img.id]
        for pos, i in enumerate([img] + others):
            i.position = pos
        self.session.flush()
        self._sync_cover(prop)
        return prop

    def list_pending_images(self):
        return self.images.list_pending()

    def review_image(self, image_id: int, status: str, admin) -> dict:
        img = self.images.get(image_id)
        if not img:
            raise NotFoundError(f"Image {image_id} not found")
        prop = img.property

        if status == ImageStatus.APPROVED:
            img.status = ImageStatus.APPROVED
            self.session.flush()
            self._sync_cover(prop)
            logger.info("Admin %s approved image %s of property %s", admin.id, image_id, prop.id)
            return {"image_id": image_id, "status": ImageStatus.APPROVED}

        path = img.path
        self.images.delete(img)
        self._sync_cover(prop)
        on_commit(lambda: image_storage.delete_files([path]))
        logger.info("Admin %s rejected (deleted) image %s of property %s", admin.id, image_id, prop.id)
        return {"image_id": image_id, "status": "REJECTED", "deleted": True}
