"""Tests guaranteeing pure domain boundaries and narrow CandidateInput invariants."""

import ast
from datetime import datetime
from pathlib import Path

import pytest

from app.domain.enums import Issue, State
from app.domain.models import CandidateInput

DOMAIN_DIR = Path(__file__).resolve().parents[1] / "app" / "domain"
FORBIDDEN_IMPORTS = {"fastapi", "sqlalchemy", "alembic", "httpx", "pydantic", "starlette"}


def test_domain_has_no_framework_or_vendor_imports() -> None:
    for path in sorted(DOMAIN_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    assert top not in FORBIDDEN_IMPORTS, f"{path.name} imports {top}"
            elif isinstance(node, ast.ImportFrom) and node.module:
                top = node.module.split(".")[0]
                assert top not in FORBIDDEN_IMPORTS, f"{path.name} imports {top}"


def test_candidate_input_validates_invariants(base_time: datetime) -> None:
    candidate = CandidateInput(
        incident_id="S01",
        version=2,
        state=State.ASSIGNED,
        issue=Issue.ROAD,
        owner_scope_id="A",
        opened_at=base_time,
        route_code="QL80",
        chainage_m=10120,
        segment_start_m=10000,
        segment_end_m=11000,
        normalized_texts=("mat duong gan cho bi lun",),
    )
    assert candidate.incident_id == "S01"

    with pytest.raises(ValueError, match="segment_start_m"):
        CandidateInput(
            incident_id="S02",
            version=1,
            state=State.PENDING,
            issue=Issue.ROAD,
            owner_scope_id="A",
            opened_at=base_time,
            segment_start_m=11000,
            segment_end_m=10000,
        )

    with pytest.raises(ValueError, match="latitude and longitude"):
        CandidateInput(
            incident_id="S03",
            version=1,
            state=State.PENDING,
            issue=Issue.ROAD,
            owner_scope_id="A",
            opened_at=base_time,
            latitude=10.5,
        )
