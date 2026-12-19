
from enum import Enum
from dataclasses import dataclass
from datetime import datetime


class PaymentStatus(Enum):
    CREATED = "CREATED"
    PROCESSING = "PROCESSING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"


class FailureType(Enum):
    NONE = "NONE"
    TEMPORARY = "TEMPORARY"
    INSUFFICIENT_FUNDS = "INSUFFICIENT_FUNDS"
    INVALID_DETAILS = "INVALID_DETAILS"
    FRAUD_SUSPECTED = "FRAUD_SUSPECTED"

@dataclass
class Transaction:
    transaction_id: str
    amount: float
    status: PaymentStatus
    idempotency_key: str
    failure_reason: str = ""
    failure_type: FailureType = FailureType.NONE
    retry_count: int = 0
    created_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
