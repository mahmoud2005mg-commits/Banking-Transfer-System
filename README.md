# Banking Transfer System

## Project Overview
A distributed banking transfer system built using CockroachDB and Python.

## Technologies
- CockroachDB v23.1
- Docker
- Python
- Psycopg 3

## Database
Database name: banking_db

### Tables
- accounts: Stores bank account information and balances.
- transactions: Stores bank transfer records and idempotency keys.

## Implemented Features
1. Bank account creation.
2. Money transfers between accounts.
3. Database transactions.
4. Idempotency key to prevent duplicate transfers.
5. Connection failover between database nodes.
6. Concurrent insertion testing.

## Testing
- Database connection test.
- Bank transfer test.
- Duplicate request test.
- Node failover test.
- 10 concurrent account insertions.

## Run the Project
Install dependencies:

```bash
python -m pip install "psycopg[binary]"
```

Run the application:

```bash
python main.py
```

Run concurrent insertion test:

```bash
python stress_test.py
```
