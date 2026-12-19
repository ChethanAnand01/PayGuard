
import sqlite3

DATABASE_NAME = "database/payments.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            idempotency_key TEXT UNIQUE NOT NULL,
            failure_reason TEXT DEFAULT '',
            failure_type TEXT DEFAULT 'NONE',
            retry_count INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS processor_records (
            transaction_id TEXT PRIMARY KEY,
            processor_status TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()



def save_transaction(transaction):
    connection = get_connection()

    connection.execute("""
        INSERT INTO transactions (
            transaction_id,
            amount,
            status,
            idempotency_key,
            failure_reason,
            failure_type,
            retry_count,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        transaction.transaction_id,
        transaction.amount,
        transaction.status.value,
        transaction.idempotency_key,
        transaction.failure_reason,
        transaction.failure_type.value,
        transaction.retry_count,
        transaction.created_at
    ))

    connection.commit()
    connection.close()



def get_transaction(transaction_id):
    connection = get_connection()

    transaction = connection.execute(
        "SELECT * FROM transactions WHERE transaction_id = ?",
        (transaction_id,)
    ).fetchone()

    connection.close()

    return transaction


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")


def get_transaction_by_key(idempotency_key):
    connection = get_connection()

    transaction = connection.execute(
        "SELECT * FROM transactions WHERE idempotency_key = ?",
        (idempotency_key,)
    ).fetchone()

    connection.close()

    return transaction



def get_transaction_by_id(transaction_id):
    connection = get_connection()

    transaction = connection.execute(
        "SELECT * FROM transactions WHERE transaction_id = ?",
        (transaction_id,)
    ).fetchone()

    connection.close()

    return transaction



def save_processor_record(transaction_id, processor_status):
    connection = get_connection()

    connection.execute("""
        INSERT OR REPLACE INTO processor_records
        (transaction_id, processor_status)
        VALUES (?, ?)
    """, (transaction_id, processor_status))

    connection.commit()
    connection.close()


def get_processor_record(transaction_id):
    connection = get_connection()

    record = connection.execute(
        "SELECT * FROM processor_records WHERE transaction_id = ?",
        (transaction_id,)
    ).fetchone()

    connection.close()

    return record


def update_transaction_status(
    transaction_id,
    status,
    failure_reason="",
    failure_type="NONE"
):
    connection = get_connection()

    connection.execute(
        """
        UPDATE transactions
        SET status = ?,
            failure_reason = ?,
            failure_type = ?
        WHERE transaction_id = ?
        """,
        (status, failure_reason, failure_type, transaction_id)
    )

    connection.commit()
    connection.close()



def migrate_database():
    connection = get_connection()

    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(transactions)"
        ).fetchall()
    ]

    if "failure_type" not in columns:
        connection.execute("""
            ALTER TABLE transactions
            ADD COLUMN failure_type TEXT DEFAULT 'NONE'
        """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    migrate_database()
    print("Database initialized successfully!")
