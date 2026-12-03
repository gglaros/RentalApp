from app.database.models.users import Role

DEMO_ACCOUNTS = {
    "OWNER": {
        "email": "owner@demo.rentalapp",
        "first_name": "Maria",
        "last_name": "Papadopoulou",
        "phone": "+30 691 000 0001",
        "role": Role.OWNER,
    },
    "TENANT": {
        "email": "tenant@demo.rentalapp",
        "first_name": "Nikos",
        "last_name": "Georgiou",
        "phone": "+30 691 000 0002",
        "role": Role.TENANT,
    },
    "ADMIN": {
        "email": "admin@demo.rentalapp",
        "first_name": "Admin",
        "last_name": "Demo",
        "phone": None,
        "role": Role.ADMIN,
    },
}

EXTRA_ACCOUNTS = [
    {
        "email": "owner2@demo.rentalapp",
        "first_name": "Kostas",
        "last_name": "Dimitriou",
        "phone": "+30 691 000 0003",
        "role": Role.OWNER,
    },
    {
        "email": "tenant2@demo.rentalapp",
        "first_name": "Eleni",
        "last_name": "Nikolaou",
        "phone": "+30 691 000 0004",
        "role": Role.TENANT,
    },
]

_DEMO_EMAILS = {a["email"] for a in DEMO_ACCOUNTS.values()} | {a["email"] for a in EXTRA_ACCOUNTS}


def is_demo_account(user) -> bool:
    return user is not None and user.email in _DEMO_EMAILS
