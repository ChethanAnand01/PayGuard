
from flask import Flask, jsonify, request, send_from_directory
from backend.database import (
    initialize_database,
    migrate_database,
    get_connection
)
from backend.payment_engine import (
    process_payment,
    verify_transaction,
    retry_payment
)

app = Flask(
    __name__,
    static_folder="../frontend",
    static_url_path="/static"
)

# Initialize database
initialize_database()
migrate_database()


def transaction_to_dict(transaction):
    return {
        "transaction_id": transaction.transaction_id,
        "amount": transaction.amount,
        "status": transaction.status.value,
        "idempotency_key": transaction.idempotency_key,
        "failure_reason": transaction.failure_reason,
        "failure_type": transaction.failure_type.value,
        "retry_count": transaction.retry_count,
        "created_at": transaction.created_at
    }


@app.route("/")
def home():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/payments", methods=["POST"])
def create_payment():
    data = request.get_json(silent=True) or {}

    try:
        amount = float(data["amount"])
        key = data["idempotency_key"]

        transaction = process_payment(amount, key)

        return jsonify(transaction_to_dict(transaction)), 201

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"error": str(error)}), 400


@app.route("/api/payments", methods=["GET"])
def get_all_payments():
    connection = get_connection()

    rows = connection.execute(
        "SELECT * FROM transactions ORDER BY created_at DESC"
    ).fetchall()

    connection.close()

    return jsonify([dict(row) for row in rows])


@app.route("/api/payments/<transaction_id>", methods=["GET"])
def get_payment(transaction_id):
    connection = get_connection()

    transaction = connection.execute(
        "SELECT * FROM transactions WHERE transaction_id = ?",
        (transaction_id,)
    ).fetchone()

    connection.close()

    if transaction is None:
        return jsonify({"error": "Transaction not found"}), 404

    return jsonify(dict(transaction))


@app.route("/api/payments/<transaction_id>/verify", methods=["POST"])
def verify_payment(transaction_id):
    try:
        transaction = verify_transaction(transaction_id)
        return jsonify(dict(transaction))

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@app.route("/api/payments/<transaction_id>/retry", methods=["POST"])
def retry_existing_payment(transaction_id):
    try:
        transaction = retry_payment(transaction_id)
        return jsonify(dict(transaction))

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


if __name__ == "__main__":
    app.run(debug=True)
