import os
import tempfile

_TMP = tempfile.mkdtemp(prefix="rental-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["UPLOAD_FOLDER"] = os.path.join(_TMP, "uploads")
os.environ["APP_ENV"] = "testing"
os.environ["SECRET_KEY"] = "test-secret-key-that-is-long-enough-1234"
os.environ["LOG_LEVEL"] = "WARNING"
