
import unittest
import uuid

from backend.app import app


class PaymentAPITests(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        self.key = "TEST_" + uuid.uuid4().hex[:10].upper()

    def test_create_payment(self):
        response = self.client.post(
            "/api/payments",
            json={
                "amount": 500,
                "idempotency_key": self.key
            }
        )

        self.assertEqual(response.status_code, 201)

        data = response.get_json()
        self.assertEqual(data["amount"], 500)
        self.assertIn("transaction_id", data)

    def test_duplicate_payment_prevention(self):
        payload = {
            "amount": 500,
            "idempotency_key": self.key
        }

        first = self.client.post("/api/payments", json=payload)
        second = self.client.post("/api/payments", json=payload)

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)

        first_id = first.get_json()["transaction_id"]
        second_id = second.get_json()["transaction_id"]

        self.assertEqual(first_id, second_id)

    def test_same_key_different_amount(self):
        self.client.post(
            "/api/payments",
            json={"amount": 500, "idempotency_key": self.key}
        )

        response = self.client.post(
            "/api/payments",
            json={"amount": 700, "idempotency_key": self.key}
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_payment_amount(self):
        response = self.client.post(
            "/api/payments",
            json={
                "amount": -100,
                "idempotency_key": self.key
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_transaction_listing(self):
        response = self.client.get("/api/payments")

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.get_json(), list)


if __name__ == "__main__":
    unittest.main()
