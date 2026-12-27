"""Validation tests ensuring docs/openapi.yaml v0.2.0 matches shared Python contracts."""

from pathlib import Path

import yaml
from openapi_spec_validator import validate

from app.core.errors import ErrorResponse
from app.domain.enums import (
    DataOrigin,
    IntegrationMode,
    Issue,
    ProviderStatus,
    Role,
    State,
    TicketStatus,
)
from app.domain.models import ProviderMeta

OPENAPI_PATH = Path(__file__).resolve().parents[2] / "docs" / "openapi.yaml"


def _load_spec() -> dict[str, object]:
    with OPENAPI_PATH.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    assert isinstance(data, dict)
    return data


def test_openapi_spec_is_valid_303() -> None:
    spec = _load_spec()
    validate(spec)
    assert spec["openapi"] == "3.0.3"
    info = spec["info"]
    assert isinstance(info, dict)
    assert info["version"] == "0.2.0"
    servers = spec["servers"]
    assert isinstance(servers, list)
    assert servers[0]["url"] == "/api/v1"


def test_shared_enums_and_schemas_align_with_openapi() -> None:
    spec = _load_spec()
    components = spec["components"]
    assert isinstance(components, dict)
    schemas = components["schemas"]
    assert isinstance(schemas, dict)

    assert set(schemas["State"]["enum"]) == {item.value for item in State}
    assert set(schemas["Issue"]["enum"]) == {item.value for item in Issue}
    assert set(schemas["Role"]["enum"]) == {item.value for item in Role}
    assert set(schemas["Ticket"]["properties"]["status"]["enum"]) == {
        item.value for item in TicketStatus
    }

    provider_props = schemas["ProviderMeta"]["properties"]
    assert set(provider_props["data_origin"]["enum"]) == {item.value for item in DataOrigin}
    assert set(provider_props["integration_mode"]["enum"]) == {
        item.value for item in IntegrationMode
    }
    assert set(provider_props["provider_status"]["enum"]) == {item.value for item in ProviderStatus}
    assert set(schemas["ProviderMeta"]["required"]) == set(ProviderMeta.__dataclass_fields__)

    error_schema = schemas["Error"]
    assert set(error_schema["properties"]) == set(ErrorResponse.model_fields)
    assert set(error_schema["required"]) == {"code", "message", "request_id"}
