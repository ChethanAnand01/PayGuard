
import uuid
import random

from backend.models import Transaction, PaymentStatus, FailureType
from backend.database import (
    save_transaction,
    get_transaction_by_key,
    get_transaction_by_id,
    save_processor_record,
    get_processor_record,
    update_transaction_status
)


def process_payment(amount, idempotency_key, simulate_timeout=False):

    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero")

    if not idempotency_key:
        raise ValueError("Idempotency key is required")

    # Check for duplicate requests
    existing = get_transaction_by_key(idempotency_key)

    if existing is not None:
        if existing["amount"] != amount:
            raise ValueError(
                "Idempotency key already used with a different amount"
            )

        return Transaction(
        transaction_id=existing["transaction_id"],
        amount=existing["amount"],
        status=PaymentStatus(existing["status"]),
        idempotency_key=existing["idempotency_key"],
        failure_reason=existing["failure_reason"],
        failure_type=FailureType(existing["failure_type"] or "NONE"),
        retry_count=existing["retry_count"],
        created_at=existing["created_at"]
        )

    # Create a new transaction
    transaction_id = "TXN_" + uuid.uuid4().hex[:12].upper()

    transaction = Transaction(
        transaction_id=transaction_id,
        amount=amount,
        status=PaymentStatus.PROCESSING,
        idempotency_key=idempotency_key
    )

    # Simulate the processor's actual decision
    processor_outcome = random.choice([
        "SUCCESS",
        "INSUFFICIENT_FUNDS",
        "TEMPORARY_FAILURE"
    ])

    # Store the processor's independent record
    if processor_outcome == "SUCCESS":
        save_processor_record(transaction_id, "SUCCESS")
    else:
        save_processor_record(transaction_id, "FAILED")

    # Handle the processor outcome
    if simulate_timeout:
        transaction.status = PaymentStatus.UNKNOWN
        transaction.failure_reason = "Processor response timeout"
        transaction.failure_type = FailureType.TEMPORARY

    elif processor_outcome == "SUCCESS":
        transaction.status = PaymentStatus.SUCCESS

    elif processor_outcome == "INSUFFICIENT_FUNDS":
        transaction.status = PaymentStatus.FAILED
        transaction.failure_reason = "Insufficient funds"
        transaction.failure_type = FailureType.INSUFFICIENT_FUNDS

    else:
        transaction.status = PaymentStatus.FAILED
        transaction.failure_reason = "Temporary processor error"
        transaction.failure_type = FailureType.TEMPORARY

    save_transaction(transaction)

    return transaction


def verify_transaction(transaction_id):

    # Find the merchant's transaction
    transaction = get_transaction_by_id(transaction_id)

    if transaction is None:
        raise ValueError("Transaction not found")

    # Only uncertain transactions need verification
    if transaction["status"] != "UNKNOWN":
        return transaction

    # Check the processor's independent record
    processor_record = get_processor_record(transaction_id)

    if processor_record is None:
        raise ValueError("Processor record not found")

    actual_status = processor_record["processor_status"]

    if actual_status == "SUCCESS":
        update_transaction_status(
            transaction_id, "SUCCESS"
        )

    elif actual_status == "FAILED":
        update_transaction_status(
            transaction_id,
            "FAILED",
            "Processor confirmed payment failure"
        )

    return get_transaction_by_id(transaction_id)



def retry_payment(transaction_id, max_retries=3):

    transaction = get_transaction_by_id(transaction_id)

    if transaction is None:
        raise ValueError("Transaction not found")

    status = transaction["status"]

    # Never retry successful payments
    if status == "SUCCESS":
        raise ValueError("Cannot retry a successful payment")

    # Never blindly retry uncertain payments
    if status == "UNKNOWN":
        raise ValueError("Verify UNKNOWN transactions before retrying")

    # Only retry temporary failures
    if status != "FAILED":
        raise ValueError("Transaction is not eligible for retry")

    if transaction["failure_type"] != "TEMPORARY":
        raise ValueError("Permanent failures cannot be retried")

    # Enforce retry limit
    if transaction["retry_count"] >= max_retries:
        raise ValueError("Maximum retry limit reached")

    # For now, simulate a temporary failure retry
    retry_outcome = random.choice(["SUCCESS", "FAILED"])

    new_retry_count = transaction["retry_count"] + 1

    if retry_outcome == "SUCCESS":
        new_status = "SUCCESS"
        reason = ""

    else:
        new_status = "FAILED"
        reason = "Temporary processor error"

    # Update merchant transaction
    connection_status = update_transaction_status(
        transaction_id,
        new_status,
        reason,
        "NONE" if new_status == "SUCCESS" else "TEMPORARY"
    )

    # Update retry count separately
    from backend.database import get_connection

    connection = get_connection()

    connection.execute(
        "UPDATE transactions SET retry_count = ? WHERE transaction_id = ?",
        (new_retry_count, transaction_id)
    )

    connection.commit()
    connection.close()

    return get_transaction_by_id(transaction_id)
