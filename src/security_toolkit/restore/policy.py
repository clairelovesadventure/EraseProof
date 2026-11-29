"""Security policies for restore candidate validation."""

from dataclasses import dataclass
from enum import Enum

from security_toolkit.core.models import DataState


class PolicyMode(str, Enum):
    STRICT_ABSENCE = "strict_absence"
    CONFIDENTIALITY_ONLY = "confidentiality_only"


@dataclass(frozen=True)
class RestorePolicy:
    mode: PolicyMode = PolicyMode.STRICT_ABSENCE

    def allowed_states(self) -> set[DataState]:
        if self.mode == PolicyMode.STRICT_ABSENCE:
            return {DataState.ABSENT}

        if self.mode == PolicyMode.CONFIDENTIALITY_ONLY:
            return {
                DataState.ABSENT,
                DataState.INACCESSIBLE,
            }

        raise ValueError("Unsupported restore policy")
