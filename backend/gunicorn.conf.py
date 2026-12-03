import os

import gunicorn.http.wsgi

gunicorn.http.wsgi.SERVER = "web"

bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"
_memory_rate_limits = os.getenv("RATELIMIT_STORAGE_URI", "memory://").startswith("memory://")
workers = int(os.getenv("WEB_CONCURRENCY", "1" if _memory_rate_limits else "3"))
threads = int(os.getenv("GUNICORN_THREADS", "4"))
timeout = int(os.getenv("GUNICORN_TIMEOUT", "60"))
graceful_timeout = 20
keepalive = 5
max_requests = 1000
max_requests_jitter = 100
reload = os.getenv("FLASK_DEBUG", "").lower() in {"1", "true", "yes", "on"}
accesslog = None
errorlog = "-"
loglevel = os.getenv("LOG_LEVEL", "info").lower()
