import pytest
from pydantic import ValidationError

from src.domain.entities.gift import Gift
from src.domain.errors.gift_already_claimed_error import GiftAlreadyClaimedError
from src.domain.errors.gift_not_claimed_error import GiftNotClaimedError


def test_gift_normalizes_empty_claimer_and_missing_detail_when_created() -> None:
    gift = Gift.model_validate(
        {
            "gift_id": "gift-1",
            "name": "Book",
            "detail": None,
            "username": "alice",
            "claimer": "",
        }
    )

    assert gift.detail == ""
    assert gift.claimer is None


def test_gift_rejects_empty_name_when_created() -> None:
    with pytest.raises(ValidationError):
        Gift(gift_id="gift-1", name="", username="alice")


def test_gift_claimed_by_sets_claimer_when_unclaimed() -> None:
    gift = Gift(gift_id="gift-1", name="Book", username="alice")

    claimed_gift = gift.claimed_by("bob")

    assert claimed_gift.claimer == "bob"
    assert gift.claimer is None


def test_gift_claimed_by_rejects_when_already_claimed() -> None:
    gift = Gift(gift_id="gift-1", name="Book", username="alice", claimer="bob")

    with pytest.raises(GiftAlreadyClaimedError):
        gift.claimed_by("carol")


def test_gift_unclaimed_by_clears_claimer_when_claimed_by_user() -> None:
    gift = Gift(gift_id="gift-1", name="Book", username="alice", claimer="bob")

    unclaimed_gift = gift.unclaimed_by("bob")

    assert unclaimed_gift.claimer is None


def test_gift_unclaimed_by_rejects_when_claimed_by_another_user() -> None:
    gift = Gift(gift_id="gift-1", name="Book", username="alice", claimer="bob")

    with pytest.raises(GiftNotClaimedError):
        gift.unclaimed_by("carol")
