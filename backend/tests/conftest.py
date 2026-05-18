import os
import shutil
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database session for testing."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def audio_storage_dir(tmp_path):
    """Provide a temporary directory for audio storage tests."""
    storage_dir = str(tmp_path / "test_audios")
    yield storage_dir
    # Cleanup
    if os.path.exists(storage_dir):
        shutil.rmtree(storage_dir, ignore_errors=True)
