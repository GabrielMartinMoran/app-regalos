import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError

from src.config.settings import load_settings
from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.sheet_snapshot_error import SheetSnapshotError
from src.infrastructure.persistence.sheet_snapshot_importer import import_sheet_snapshot
from src.infrastructure.persistence.sheet_snapshot_parser import parse_sheet_snapshot


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import Google Sheets snapshot into SQLite")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    arguments = parser.parse_args(argv)
    try:
        payload = json.loads(arguments.input.read_text(encoding="utf-8"))
        snapshot = parse_sheet_snapshot(payload)
        settings = load_settings()
        database = Database.connect(settings.database_url)
        try:
            summary = import_sheet_snapshot(database, snapshot, dry_run=arguments.dry_run)
        finally:
            database.dispose()
    except (OSError, json.JSONDecodeError, SheetSnapshotError, SQLAlchemyError) as error:
        print(f"Migration failed: {error}", file=sys.stderr)
        return 1
    action = "Dry run" if arguments.dry_run else "Imported"
    print(f"{action}: users={summary.users} gifts={summary.gifts} claimed={summary.claimed_gifts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
