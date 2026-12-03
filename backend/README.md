# rentalApp – backend

Flask 3 + SQLAlchemy 2 + PostgreSQL REST API για ενοικιάσεις ακινήτων (owners, tenants, admin).

## Αρχιτεκτονική

```
app/
  api/            routes (v1), schemas (marshmallow), error handlers, /health
  auth/           JWT, require_auth(*roles)
  services/       business logic (καμία γνώση HTTP)
  repositories/   πρόσβαση στη βάση (SQLAlchemy), eager loading στο loading.py
  database/       models, engine, session (unit of work με on_commit/on_rollback)
  common/         domain exceptions, μετάφραση IntegrityError
  extensions.py   rate limiting
migrations/       Alembic
```

Κάθε request: `route → schema validation → service → repository`, ένα commit ανά request (`session_scope`).

## Τοπικά

```bash
python -m venv rentalenv && source rentalenv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env            # συμπλήρωσε POSTGRES_* και SECRET_KEY
python -m app.migrate           # φτιάχνει / ενημερώνει τους πίνακες
flask --app main create-admin admin@example.com
python main.py
```

## Tests

```bash
pytest
```

Τα tests τρέχουν σε SQLite και ελέγχουν δικαιώματα, transactions, validation, rate limiting,
έλεγχο εικόνων, N+1 queries και ότι τα migrations παράγουν το ίδιο schema με τα models.

## Docker / production

Το image τρέχει `python -m app.migrate` και μετά `gunicorn`, ως non-root χρήστης, με healthcheck στο `/health`.

| Μεταβλητή | Τι κάνει |
|---|---|
| `APP_ENV=production` | απαιτεί `SECRET_KEY`, ενεργοποιεί HSTS |
| `PROXY_COUNT=1` | πραγματική IP χρήστη πίσω από nginx |
| `RATELIMIT_STORAGE_URI=redis://redis:6379/0` | κοινό rate limit για πολλούς workers |
| `WEB_CONCURRENCY` | αριθμός gunicorn workers |

Χρήσιμες εντολές: `flask --app main prune-tokens`, `flask --app main db-upgrade`.

Νέο migration μετά από αλλαγή σε model:

```bash
alembic revision --autogenerate -m "περιγραφή"
alembic upgrade head
```

## Demo mode

Με `DEMO_MODE=1`:

- η σελίδα login δείχνει κουμπιά «Log in as Owner / Tenant / Admin» (`POST /api/v1/users/demo-login`),
- εμφανίζεται μπάρα «Demo version» και τα demo accounts δεν μπορούν να αλλάξουν email/κωδικό ή να διαγραφούν.

Φόρτωση δεδομένων (σβήνει ΟΛΑ τα δεδομένα και τις φωτογραφίες):

```bash
flask --app main seed-demo --yes
```

Αν βάλεις δικές σου φωτογραφίες (jpg/png/webp) στον φάκελο `backend/demo_assets/`, χρησιμοποιούνται αντί για τις εικόνες που παράγονται αυτόματα.

Επαναφορά κάθε βράδυ στις 04:17 (crontab στον server):

```
17 4 * * * cd /opt/rentalApp && docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T backend flask --app main seed-demo --yes >> /var/log/rentalapp-demo-reset.log 2>&1
```
