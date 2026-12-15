from src.domain.entities.gift import Gift
from src.infrastructure.persistence.database import Database
from src.infrastructure.repositories.sqlite_gift_repository import SqliteGiftRepository
from src.infrastructure.repositories.sqlite_user_repository import SqliteUserRepository
from src.infrastructure.security.password_hasher import hash_password
from tests.support import insert_gift, insert_user


def test_user_repository_finds_user_by_credentials(database: Database) -> None:
    insert_user(database, "alice", password="secret", groups=[1])
    repository = SqliteUserRepository(database)

    user = repository.get_by_credentials("alice", hash_password("secret"))

    assert user is not None
    assert user.username == "alice"
    assert repository.get_by_credentials("alice", hash_password("wrong")) is None


def test_user_repository_filters_users_by_shared_groups(database: Database) -> None:
    insert_user(database, "alice", groups=[1])
    insert_user(database, "bob", groups=[2, 3])
    insert_user(database, "carol", groups=[4])
    repository = SqliteUserRepository(database)

    users = repository.get_by_groups(frozenset({1, 2}))

    assert {user.username for user in users} == {"alice", "bob"}


def test_gift_repository_persists_and_updates_gift(database: Database) -> None:
    insert_user(database, "alice")
    insert_user(database, "bob")
    repository = SqliteGiftRepository(database)
    gift = Gift(gift_id="gift-1", name="Book", detail="", username="alice")

    repository.add(gift)
    stored = repository.get("alice", "gift-1")
    assert stored == gift

    repository.update(gift.with_details("New Book", "Updated").claimed_by("bob"))
    updated = repository.get_by_id("gift-1")
    assert updated is not None
    assert updated.name == "New Book"
    assert updated.detail == "Updated"
    assert updated.claimer == "bob"

    assert repository.list_by_claimer("bob") == [updated]
    repository.delete("gift-1")
    assert repository.get_by_id("gift-1") is None


def test_gift_repository_lists_gifts_by_owner(database: Database) -> None:
    insert_user(database, "alice")
    insert_gift(database, "gift-1", username="alice")
    insert_gift(database, "gift-2", username="alice")
    repository = SqliteGiftRepository(database)

    gifts = repository.list_by_username("alice")

    assert {gift.gift_id for gift in gifts} == {"gift-1", "gift-2"}
