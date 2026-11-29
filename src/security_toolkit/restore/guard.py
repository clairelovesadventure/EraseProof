"""Optional interface for guarded restoration."""

from abc import abstractmethod

from security_toolkit.adapters.base import TestingAdapter


class GuardAdapter(TestingAdapter):
    """Extends the testing interface with isolated restoration."""

    @abstractmethod
    def restore_isolated(self, backup_id: str) -> str:
        """Restore into an isolated candidate and return its ID."""
        raise NotImplementedError

    @abstractmethod
    def activate_candidate(self, candidate_id: str) -> None:
        """Activate a candidate only after successful validation."""
        raise NotImplementedError

    @abstractmethod
    def discard_candidate(self, candidate_id: str) -> None:
        """Discard a rejected or unverifiable candidate."""
        raise NotImplementedError
