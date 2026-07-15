from dataclasses import dataclass


@dataclass
class Sample:
    sample_id: str
    name: str
    avg_production_seconds: int
    yield_rate: float


class DomainError(Exception):
    """Raised when a domain rule is violated (e.g. duplicate sample_id)."""


class NotFoundError(Exception):
    """Raised when a lookup finds no matching records."""
