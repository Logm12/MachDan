"""Shared domain enums matching docs/openapi.yaml v0.2.0."""

from enum import StrEnum


class State(StrEnum):
    NEW = "NEW"
    PENDING = "PENDING"
    ASSIGNED = "ASSIGNED"
    ESCALATED = "ESCALATED"
    WAITING = "WAITING"
    CLOSED = "CLOSED"


class Issue(StrEnum):
    ROAD = "ROAD"
    LIGHT = "LIGHT"
    DRAIN = "DRAIN"
    WASTE_STOP = "WASTE_STOP"
    WASTE_TIME = "WASTE_TIME"


class Role(StrEnum):
    OFFICER = "OFFICER"
    LEADER = "LEADER"
    UNIT = "UNIT"
    IOC = "IOC"
    CHANNEL = "CHANNEL"


class TicketStatus(StrEnum):
    INBOX = "INBOX"
    VERIFIED = "VERIFIED"
    EXCLUDED = "EXCLUDED"


class DataOrigin(StrEnum):
    SYNTHETIC = "synthetic"
    AUTHORIZED = "authorized"


class IntegrationMode(StrEnum):
    SIMULATED = "simulated"
    LIVE = "live"
    DISABLED = "disabled"


class ProviderStatus(StrEnum):
    AVAILABLE = "available"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


class SentimentLabel(StrEnum):
    POS = "POS"
    NEG = "NEG"
    NEU = "NEU"


class DeliveryStatus(StrEnum):
    QUEUED = "QUEUED"
    SENT = "SENT"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"


class DeliveryResolution(StrEnum):
    CONFIRMED = "CONFIRMED"
    NO_RESPONSE = "NO_RESPONSE"
    UNRESOLVED = "UNRESOLVED"
    REVIEWED_RESOLVED = "REVIEWED_RESOLVED"


class ScopeFlag(StrEnum):
    IN_SCOPE = "IN_SCOPE"
    SUSPECTED_SPAM = "SUSPECTED_SPAM"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"
    UNKNOWN = "UNKNOWN"


class CandidateAction(StrEnum):
    LINK = "LINK"
    VERIFY_RECURRENCE = "VERIFY_RECURRENCE"
    CREATE_RELATED = "CREATE_RELATED"


class RecommendedAction(StrEnum):
    ASSIGN = "ASSIGN"
    REQUEST_SUPPORT = "REQUEST_SUPPORT"


class ContractStatus(StrEnum):
    ACTIVE = "ACTIVE"
    STOPPED = "STOPPED"
    UNKNOWN = "UNKNOWN"


class VerificationStatus(StrEnum):
    DEMO = "DEMO"
    VERIFIED = "VERIFIED"


class EscalationStatus(StrEnum):
    RECOMMENDED = "RECOMMENDED"
    PROPOSED = "PROPOSED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    RESOLVED = "RESOLVED"


class EscalationTrigger(StrEnum):
    OVERDUE = "OVERDUE"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"
    TRENDING = "TRENDING"
    MENTION_THRESHOLD = "MENTION_THRESHOLD"
    DISPUTE = "DISPUTE"


class HandoffKind(StrEnum):
    ASSIGNMENT = "ASSIGNMENT"
    SUPPORT = "SUPPORT"
    ESCALATION = "ESCALATION"


class HandoffStatus(StrEnum):
    PENDING = "PENDING"
    RECEIVED = "RECEIVED"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"


class ResultStatus(StrEnum):
    SUBMITTED = "SUBMITTED"
    RETURNED = "RETURNED"
    APPROVED = "APPROVED"


class CoverageFlag(StrEnum):
    CHECK = "CHECK"
    OK = "OK"
    NO_DATA = "NO_DATA"


class ReportingUnit(StrEnum):
    UNIQUE_VALID_TICKETS = "UNIQUE_VALID_TICKETS"


class ImportOutcome(StrEnum):
    CREATED = "CREATED"
    DUPLICATE = "DUPLICATE"
    CONFLICT = "CONFLICT"
    INVALID = "INVALID"
