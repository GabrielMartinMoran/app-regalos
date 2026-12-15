from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from src.infrastructure.persistence.database import Database

ALEMBIC_INI_PATH = Path(__file__).resolve().parents[1] / "alembic.ini"


def test_alembic_upgrade_creates_users_and_gifts_tables(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'migration.db'}"
    alembic_config = Config(str(ALEMBIC_INI_PATH))
    alembic_config.set_main_option("sqlalchemy.url", database_url)

    command.upgrade(alembic_config, "head")

    database = Database.connect(database_url)
    try:
        inspector = inspect(database.engine)
        assert {"users", "gifts"} <= set(inspector.get_table_names())
        assert {column["name"] for column in inspector.get_columns("users")} == {
            "username",
            "hashed_password",
            "name",
            "groups",
        }
        assert {column["name"] for column in inspector.get_columns("gifts")} == {
            "gift_id",
            "username",
            "name",
            "detail",
            "claimer",
        }
    finally:
        database.dispose()


def test_alembic_downgrade_removes_tables(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'migration.db'}"
    alembic_config = Config(str(ALEMBIC_INI_PATH))
    alembic_config.set_main_option("sqlalchemy.url", database_url)
    command.upgrade(alembic_config, "head")

    command.downgrade(alembic_config, "base")

    database = Database.connect(database_url)
    try:
        inspector = inspect(database.engine)
        assert not {"users", "gifts"} & set(inspector.get_table_names())
    finally:
        database.dispose()
