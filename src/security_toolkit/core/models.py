"""Shared data models for lifecycle security testing."""

from dataclasses import dataclass
from enum import Enum


class Verdict(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    INCONCLUSIVE = "inconclusive"


class DataState(str, Enum):
    ACCESSIBLE = "accessible"
    INACCESSIBLE = "inaccessible"
    ABSENT = "absent"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Observation:
    subject_id: str
    state: DataState
    source: str
    scope: str


@dataclass(frozen=True)
class CheckResult:
    check_id: str
    verdict: Verdict
    expected: str
    observed: Observation
    message: str
