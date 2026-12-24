"""Terminal authority contracts reject duplicated intent and repository facts."""

import pytest
from pydantic import ValidationError

from ethos.contracts.semantic import Commitment


def test_commitment_contains_only_change_identity_and_acceptance() -> None:
    payload = {
        "schema_version": 3,
        "id": "change:repository-effect-transaction-closure",
        "acceptance": (
            "repository-transaction:Official OpenSpec is the sole tracked intent carrier",
            "repository-transaction:Acceptance intent is compiled",
        ),
    }

    commitment = Commitment.model_validate(payload)

    assert set(commitment.model_dump()) == {"schema_version", "id", "acceptance"}
    with pytest.raises(ValidationError, match="extra_forbidden"):
        Commitment.model_validate(payload | {"parallel_authority": "forbidden"})
