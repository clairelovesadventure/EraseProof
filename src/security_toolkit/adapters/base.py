"""Base interface for applications under security testing."""

from abc import ABC, abstractmethod


class TestingAdapter(ABC):
    """Defines operations required by lifecycle security tests."""

    @abstractmethod
    def create_data(self, subject_id: str, payload: bytes) -> None:
        """Create test data associated with a subject."""
        raise NotImplementedError

    @abstractmethod
    def read_data(self, subject_id: str) -> bytes | None:
        """Read data through the application's normal interface."""
        raise NotImplementedError

    @abstractmethod
    def delete_data(self, subject_id: str) -> None:
        """Request deletion of a subject's data."""
        raise NotImplementedError

    @abstractmethod
    def create_backup(self) -> str:
        """Create a backup and return its identifier."""
        raise NotImplementedError

    @abstractmethod
    def restore_backup(self, backup_id: str) -> None:
        """Exercise the application's restore operation in a test environment."""
        raise NotImplementedError
