from typing import Any

from flask.testing import FlaskClient

from src.infrastructure.persistence.database import Database
from tests.support import insert_gift, insert_user


def _auth_headers(client: FlaskClient, username: str, password: str = "secret") -> dict[str, str]:
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200
    payload = response.get_json()
    assert isinstance(payload, dict)
    token = payload["token"]
    assert isinstance(token, str)
    return {"Authorization": token}


def _create_gift(
    client: FlaskClient,
    headers: dict[str, str],
    *,
    name: str = "Book",
    detail: str = "Nice book",
) -> str:
    response = client.post(
        "/api/gifts",
        headers=headers,
        json={"name": name, "detail": detail, "gift_id": "ignored"},
    )
    assert response.status_code == 201
    gifts = client.get("/api/gifts", headers=headers).get_json()
    assert isinstance(gifts, list)
    target = next(gift for gift in gifts if gift["name"] == name)
    gift_id = target["gift_id"]
    assert isinstance(gift_id, str)
    return gift_id


def _gift_list(client: FlaskClient, path: str, headers: dict[str, str]) -> list[Any]:
    response = client.get(path, headers=headers)
    assert response.status_code == 200
    payload = response.get_json()
    assert isinstance(payload, list)
    return payload


def test_login_returns_bearer_token_when_credentials_are_valid(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice")

    response = client.post(
        "/api/auth/login",
        json={"username": "alice", "password": "secret"},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert isinstance(payload, dict)
    assert payload["token"].startswith("Bearer ")


def test_login_returns_forbidden_when_credentials_are_invalid(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice")

    response = client.post(
        "/api/auth/login",
        json={"username": "alice", "password": "wrong"},
    )

    assert response.status_code == 403
    assert response.get_json() == {"message": "Forbidden"}


def test_api_rejects_requests_without_token(client: FlaskClient) -> None:
    assert client.get("/api/users").status_code == 403
    assert client.get("/api/gifts").status_code == 403
    assert client.post("/api/gifts", json={"name": "Book"}).status_code == 403


def test_list_users_returns_users_sharing_a_group(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice", name="Alice", groups=[1])
    insert_user(database, "bob", name="Bob", groups=[1, 2])
    insert_user(database, "carol", name="Carol", groups=[3])
    headers = _auth_headers(client, "alice")

    users = _gift_list(client, "/api/users", headers)

    assert {user["username"] for user in users} == {"alice", "bob"}
    alice = next(user for user in users if user["username"] == "alice")
    assert alice == {"username": "alice", "name": "Alice", "groups": [1]}


def test_get_user_returns_not_found_when_user_does_not_exist(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice")
    headers = _auth_headers(client, "alice")

    response = client.get("/api/users/unknown", headers=headers)

    assert response.status_code == 400
    assert response.get_json() == {"message": "User not found"}


def test_create_list_update_and_delete_gift_flow(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice")
    headers = _auth_headers(client, "alice")

    gift_id = _create_gift(client, headers)

    own_gifts = _gift_list(client, "/api/gifts", headers)
    assert len(own_gifts) == 1
    assert own_gifts[0]["gift_id"] == gift_id
    assert own_gifts[0]["username"] == "alice"
    assert own_gifts[0]["claimer"] is None

    fetched = client.get(f"/api/gifts/alice/{gift_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.get_json()["name"] == "Book"

    updated = client.put(
        "/api/gifts",
        headers=headers,
        json={"gift_id": gift_id, "name": "New Book", "detail": "Updated"},
    )
    assert updated.status_code == 200
    assert client.get(f"/api/gifts/alice/{gift_id}", headers=headers).get_json() == {
        "gift_id": gift_id,
        "name": "New Book",
        "detail": "Updated",
        "claimer": None,
        "username": "alice",
    }

    deleted = client.delete(f"/api/gifts/{gift_id}", headers=headers)
    assert deleted.status_code == 200
    missing = client.get(f"/api/gifts/alice/{gift_id}", headers=headers)
    assert missing.status_code == 400
    assert missing.get_json() == {"message": "Gift not found"}


def test_create_gift_rejects_empty_name(client: FlaskClient, database: Database) -> None:
    insert_user(database, "alice")
    headers = _auth_headers(client, "alice")

    response = client.post("/api/gifts", headers=headers, json={"name": "", "detail": ""})

    assert response.status_code == 400
    assert "name" in response.get_json()["message"]


def test_claim_and_unclaim_gift_flow(client: FlaskClient, database: Database) -> None:
    insert_user(database, "alice")
    insert_user(database, "bob")
    insert_user(database, "carol")
    insert_gift(database, "gift-1", username="alice")
    bob_headers = _auth_headers(client, "bob")
    carol_headers = _auth_headers(client, "carol")

    claimed = client.post("/api/gifts/alice/gift-1/claim", headers=bob_headers)
    assert claimed.status_code == 200

    claims = _gift_list(client, "/api/gifts/claims", headers=bob_headers)
    assert len(claims) == 1
    assert claims[0]["claimer"]["username"] == "bob"
    assert claims[0]["user"]["username"] == "alice"
    assert claims[0]["username"] == "alice"

    duplicate_claim = client.post("/api/gifts/alice/gift-1/claim", headers=carol_headers)
    assert duplicate_claim.status_code == 400
    assert duplicate_claim.get_json() == {"message": "Gift already claimed"}

    wrong_unclaim = client.post("/api/gifts/alice/gift-1/unclaim", headers=carol_headers)
    assert wrong_unclaim.status_code == 400
    assert wrong_unclaim.get_json() == {"message": "Gift not claimed"}

    unclaimed = client.post("/api/gifts/alice/gift-1/unclaim", headers=bob_headers)
    assert unclaimed.status_code == 200
    assert _gift_list(client, "/api/gifts/claims", headers=bob_headers) == []


def test_user_gifts_hide_own_list_and_include_owner_and_claimer(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice", name="Alice")
    insert_user(database, "bob", name="Bob")
    insert_gift(database, "gift-1", username="alice", claimer="bob")
    alice_headers = _auth_headers(client, "alice")
    bob_headers = _auth_headers(client, "bob")

    own_view = client.get("/api/gifts/alice", headers=alice_headers)
    assert own_view.status_code == 403

    gifts = _gift_list(client, "/api/gifts/alice", bob_headers)
    assert len(gifts) == 1
    assert gifts[0]["user"] == {"username": "alice", "name": "Alice", "groups": []}
    assert gifts[0]["claimer"] == {"username": "bob", "name": "Bob", "groups": []}


def test_claim_rejects_own_gift(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice")
    insert_gift(database, "gift-1", username="alice")
    headers = _auth_headers(client, "alice")

    own_claim = client.post("/api/gifts/alice/gift-1/claim", headers=headers)

    assert own_claim.status_code == 403


def test_claim_returns_not_found_when_gift_does_not_exist(
    client: FlaskClient,
    database: Database,
) -> None:
    insert_user(database, "alice")
    insert_user(database, "bob")
    insert_gift(database, "gift-1", username="alice")
    headers = _auth_headers(client, "bob")

    missing_claim = client.post("/api/gifts/alice/missing/claim", headers=headers)

    assert missing_claim.status_code == 400
    assert missing_claim.get_json() == {"message": "Gift not found"}


def test_root_serves_frontend_index(client: FlaskClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.content_type.startswith("text/html")
