# Mạch Dân • MVP Backend Foundation (v0.2)

Nền backend dùng chung cho mốc `T2-01` đến `T2-04`. Các endpoint nghiệp vụ `/api/v1/*`, schema bảng nghiệp vụ (`BE-1`), xác thực người dùng, worker và giao diện web **chưa được triển khai** ở mốc này.

## Yêu cầu môi trường

- Python `3.12`
- `uv`
- Docker + Docker Compose (để chạy PostgreSQL/PostGIS cục bộ)

## Thiết lập cục bộ

1. Tạo tệp `.env` từ mẫu (không commit `.env`):

```powershell
Copy-Item .env.example .env
```

2. Cài dependency theo lockfile từ thư mục `backend/`:

```powershell
cd backend
uv sync --frozen
```

## Khởi động, migration và tắt dịch vụ

```powershell
# Khởi động PostgreSQL/PostGIS (từ gốc repo)
docker compose up -d db

# Chạy migration khi đã có revision ở BE-1 (từ backend/)
uv run alembic upgrade head

# Chạy API cục bộ (từ backend/)
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Tắt dịch vụ (GIỮ NGUYÊN volume dữ liệu, không dùng -v)
docker compose down
```

### Health endpoints (nội bộ)

- `GET /health/live`: kiểm tra process sống, độc lập với DB và vendor.
- `GET /health/ready`: kiểm tra kết nối DB và revision Alembic; không phụ thuộc nhà cung cấp bên ngoài. Ở mốc nền chưa có revision migration nên `/health/ready` trả `503 SCHEMA_REVISION_MISSING` khi DB kết nối được nhưng chưa có revision (không giả lập ready).

## Kiểm tra chất lượng (từ `backend/`)

```powershell
uv run ruff format --check .
uv run ruff check .
uv run mypy app
uv run pytest -m "not integration"
```

Integration test cần PostgreSQL/PostGIS thật:

```powershell
uv run pytest -m integration
```

## Bàn giao cho Tech 1 (import paths chính)

- Enums dùng chung khớp `docs/openapi.yaml` v0.2.0: `app.domain.enums` (`State`, `Issue`, `Role`, `TicketStatus`, `DataOrigin`, `IntegrationMode`, `ProviderStatus`, `SentimentLabel`, `DeliveryStatus`, `DeliveryResolution`, `ScopeFlag`, `CandidateAction`, `RecommendedAction`, `ContractStatus`, `VerificationStatus`, `EscalationStatus`, `EscalationTrigger`, `HandoffKind`, `HandoffStatus`, `ResultStatus`, `CoverageFlag`, `ReportingUnit`, `ImportOutcome`)
- DTO/model thuần: `app.domain.models` (`ProviderMeta`, `SignalRecord`, `TrendQuery`, `TrendResult`, `SentimentRequest`, `SentimentResult`, `DeliveryRequest`, `DeliveryReceipt`, `DeliveryOutcome`, `CandidateInput`)
- Cổng provider và Clock: `app.domain.ports` (`Clock`, `TrendProvider`, `SentimentProvider`, `DeliveryProvider`)
- Triển khai mô phỏng & stub: `app.integrations.simulated`, `app.integrations.unavailable`, `app.integrations.factory.build_providers`
- Clock & lỗi chuẩn: `app.core.clock` (`SystemClock`, `FixedClock`, `build_clock`), `app.core.errors` (`AppError`, `ErrorResponse`, `ProviderError`, `ProviderUnavailableError`, `ProviderDisabledError`, `ProviderTimeoutError`, `StaleVersionError`, `CommandConflictError`, `InvalidStateError`)
- FastAPI DI: `app.api.dependencies` (`get_clock`, `get_trend_provider`, `get_sentiment_provider`, `get_delivery_provider`, `get_app_settings`, `get_readiness_probe`)

## Tài liệu gốc

- `AGENTS.md`, `START_HERE.md`, `TECH_ASSIGNMENTS.md`
- `docs/`: `PRD.md`, `ARCHITECTURE.md`, `DATABASE.md`, `openapi.yaml`, `AI_SPEC.md`, `UI_SPEC.md`, `TEST_PLAN.md`
- `prompts/`: quy trình từng mốc
