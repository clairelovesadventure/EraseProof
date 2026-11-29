"""Write security evidence as JSON files."""

import json
from pathlib import Path

from security_toolkit.evidence.models import Evidence, SuiteEvidence


def write_evidence(
    evidence: Evidence | SuiteEvidence,
    output_dir: str | Path = "evidence-output",
) -> Path:
    """Serialize evidence into a new JSON file."""

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    file_path = directory / f"{evidence.run_id}.json"

    with file_path.open("x", encoding="utf-8") as file:
        json.dump(
            evidence.to_dict(),
            file,
            indent=2,
            ensure_ascii=False,
        )

    return file_path
