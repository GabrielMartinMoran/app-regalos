import json
from pathlib import Path

from alembic import command
from alembic.config import Config
from pydantic import SecretStr
from pytest import MonkeyPatch
from sqlalchemy import func, select

from src.config.settings import Settings
from src.entrypoints import import_sheets_snapshot
from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.orm.user_record import UserRecord

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ALEMBIC_INI_PATH = PROJECT_ROOT / "alembic.ini"
SNAPSHOT = {
    "Users": [
        {
            "username": "alice",
            "hashed_password": "hash-alice",
            "name": "Alice",
            "groups": "1",
        }
    ],
    "Gifts": [],
}


def test_main_imports_snapshot_and_reports_counts(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    database_url = f"sqlite:///{tmp_path / 'cli.db'}"
    alembic_config = Config(str(ALEMBIC_INI_PATH))
    alembic_config.set_main_option("sqlalchemy.url", database_url)
    command.upgrade(alembic_config, "head")
    snapshot_path = tmp_path / "snapshot.json"
    snapshot_path.write_text(json.dumps(SNAPSHOT), encoding="utf-8")
    monkeypatch.setattr(
        import_sheets_snapshot,
        "load_settings",
        lambda: Settings(
            database_url=database_url,
            jwt_secret=SecretStr("test-secret"),
        ),
    )

    exit_code = import_sheets_snapshot.main(["--input", str(snapshot_path)])

    assert exit_code == 0
    database = Database.connect(database_url)
    try:
        with database.session() as session:
            assert session.scalar(select(func.count()).select_from(UserRecord)) == 1
    finally:
        database.dispose()


def test_main_returns_error_when_snapshot_file_is_missing(tmp_path: Path) -> None:
    exit_code = import_sheets_snapshot.main(["--input", str(tmp_path / "missing.json")])

    assert exit_code == 1
