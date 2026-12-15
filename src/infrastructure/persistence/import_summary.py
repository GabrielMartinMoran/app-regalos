from dataclasses import dataclass


@dataclass(frozen=True)
class ImportSummary:
    users: int
    gifts: int
    claimed_gifts: int
