from sqlalchemy import or_, select

from app.database.models.enums import PropertyStatus
from app.database.models.property import Property
from app.repositories.loading import PROPERTY_CARD

_SORTS = {
    "price_asc": Property.price.asc(),
    "price_desc": Property.price.desc(),
    "sqft_desc": Property.square_feet.desc(),
    "newest": Property.id.desc(),
}


class PropertiesRepository:
    def __init__(self, session):
        self.session = session

    def create(self, prop: Property) -> Property:
        self.session.add(prop)
        self.session.flush()
        return prop

    def get(self, prop_id: int) -> Property | None:
        return self.session.get(Property, prop_id)

    def find_by_address_and_unit(self, address: str, unit_number: str) -> Property | None:
        stmt = select(Property).where(Property.address == address, Property.unit_number == unit_number)
        return self.session.scalar(stmt)

    def search_approved(
        self,
        q=None,
        min_price=None,
        max_price=None,
        min_sqft=None,
        max_sqft=None,
        sort="newest",
        limit=50,
        offset=0,
    ) -> list[Property]:
        stmt = select(Property).where(Property.status == PropertyStatus.APPROVED)

        if q:
            like = f"%{q.strip()}%"
            stmt = stmt.where(or_(Property.address.ilike(like), Property.description.ilike(like)))
        if min_price is not None:
            stmt = stmt.where(Property.price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Property.price <= max_price)
        if min_sqft is not None:
            stmt = stmt.where(Property.square_feet >= min_sqft)
        if max_sqft is not None:
            stmt = stmt.where(Property.square_feet <= max_sqft)

        stmt = (
            stmt.options(*PROPERTY_CARD)
            .order_by(_SORTS.get(sort, _SORTS["newest"]))
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.scalars(stmt))

    def list_all(self, limit=50, offset=0) -> list[Property]:
        stmt = (
            select(Property).options(*PROPERTY_CARD).order_by(Property.id.desc()).limit(limit).offset(offset)
        )
        return list(self.session.scalars(stmt))

    def list_by_owner(self, owner_id: int, limit=50, offset=0) -> list[Property]:
        stmt = (
            select(Property)
            .where(Property.owner_id == owner_id)
            .options(*PROPERTY_CARD)
            .order_by(Property.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.scalars(stmt))

    def update(self, prop: Property, **fields) -> Property:
        for key, value in fields.items():
            setattr(prop, key, value)
        self.session.flush()
        return prop

    def delete(self, prop: Property) -> None:
        self.session.delete(prop)
        self.session.flush()
