# PayGuard — Payment Failure Detection and Recovery System

A simulated payment reliability platform built using Python, Flask, SQLite, HTML, CSS and JavaScript.

## Overview

PayGuard simulates payment processing and helps merchants monitor failed transactions, identify temporary failures and recover eligible payments safely.

The system focuses on payment reliability, duplicate request prevention and transaction consistency.

## Features

- Simulated payment processing with success and failure outcomes.
- Unique transaction IDs.
- Idempotency-based duplicate payment prevention.
- Failure classification: temporary and permanent.
- UNKNOWN transaction handling and processor verification.
- Controlled retry mechanism with retry limits.
- SQLite-based transaction persistence.
- Merchant dashboard with transaction monitoring.
- REST API for payment operations.
- Automated backend tests.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Testing | Python unittest |
| Version control | Git |

## Architecture

```text
Customer / Merchant
        |
        v
   Web Dashboard
        |
        v
    Flask REST API
        |
        v
   Payment Engine
      /      \
     v        v
 SQLite DB   Simulated Processor
     |
     v
 Transaction Records
```

## Payment Lifecycle

```text
CREATED
   |
   v
PROCESSING
   |
   +------> SUCCESS
   |
   +------> FAILED
   |
   +------> UNKNOWN
```

UNKNOWN transactions must be verified before another payment attempt.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/payments` | Create a payment |
| GET | `/api/payments` | List transactions |
| GET | `/api/payments/<id>` | Retrieve a transaction |
| POST | `/api/payments/<id>/verify` | Verify uncertain transaction |
| POST | `/api/payments/<id>/retry` | Retry eligible failure |

## Run Locally

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install Flask
```

4. Start the application:

```bash
python -m backend.app
```

5. Open:

```text
http://127.0.0.1:5000/
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## Reliability Principles

- Prevent duplicate payment creation using idempotency keys.
- Never retry successful transactions.
- Verify UNKNOWN transactions before retrying.
- Do not retry permanent failures.
- Limit the number of retry attempts.

## Project Scope

This is an educational simulation. It does not process real payments, store card information or connect to actual banking infrastructure.

## Author

Chethan Anand Megavath

Developed as a software engineering portfolio project.


## Dashboard Preview

![PayGuard Dashboard](screenshots/dashboard.png)
