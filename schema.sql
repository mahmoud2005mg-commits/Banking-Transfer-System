
CREATE DATABASE IF NOT EXISTS banking_db;

USE banking_db;

CREATE TABLE accounts (
    account_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_number STRING UNIQUE NOT NULL,
    owner_name STRING NOT NULL,
    balance DECIMAL(18,2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT positive_balance CHECK (balance >= 0)
);

CREATE TABLE transactions (
    transaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sender_account_id UUID NOT NULL REFERENCES accounts(account_id),
    receiver_account_id UUID NOT NULL REFERENCES accounts(account_id),
    amount DECIMAL(18,2) NOT NULL,
    idempotency_key UUID NOT NULL UNIQUE,
    status STRING NOT NULL DEFAULT 'COMPLETED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT positive_amount CHECK (amount > 0),
    CONSTRAINT different_accounts CHECK (
        sender_account_id != receiver_account_id
    )
);
