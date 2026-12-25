
import psycopg
import uuid
import time
from decimal import Decimal, InvalidOperation


# Database configuration
DATABASE_CONFIG = {
    "host": "localhost",
    "dbname": "banking_db",
    "user": "root",
    "sslmode": "disable"
}

# Available database nodes
NODES = [26257, 26258, 26259]


# Connect to the first available node
def connect_to_database():

    for port in NODES:

        try:
            print(f"Trying Node on port {port}...")

            conn = psycopg.connect(
                **DATABASE_CONFIG,
                port=port,
                connect_timeout=3
            )

            print(f"Connected successfully to port {port}!")
            return conn

        except psycopg.OperationalError:
            print(f"Node on port {port} is unavailable.")

    raise ConnectionError("All database nodes are unavailable!")


# Display all bank accounts
def show_accounts():

    conn = connect_to_database()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT account_number, owner_name, balance
                FROM accounts
                ORDER BY account_number;
            """)

            accounts = cur.fetchall()

            print("\n--- Bank Accounts ---")

            for account in accounts:
                print(
                    f"Account: {account[0]} | "
                    f"Owner: {account[1]} | "
                    f"Balance: {account[2]}"
                )

    finally:
        conn.close()


# Get an existing transaction using its idempotency key
def find_transaction(idempotency_key):

    conn = connect_to_database()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT transaction_id, status
                FROM transactions
                WHERE idempotency_key = %s;
            """, (idempotency_key,))

            return cur.fetchone()

    finally:
        conn.close()


# Transfer money between two accounts
def transfer_money(sender, receiver, amount, idempotency_key):

    if sender == receiver:
        raise ValueError("Sender and receiver must be different.")

    amount = Decimal(str(amount)).quantize(Decimal("0.01"))

    if amount <= 0:
        raise ValueError("Transfer amount must be positive.")

    # Keep the same key across all retry attempts
    idempotency_key = uuid.UUID(str(idempotency_key))

    # Retry serialization failures up to 5 times
    for attempt in range(5):

        try:
            conn = connect_to_database()

            with conn:
                with conn.cursor() as cur:

                    # Check if this request was already processed
                    cur.execute("""
                        SELECT transaction_id, status
                        FROM transactions
                        WHERE idempotency_key = %s;
                    """, (idempotency_key,))

                    existing = cur.fetchone()

                    if existing:
                        print("Duplicate request! Transfer skipped.")
                        print("Existing transaction:", existing[0])
                        return

                    # Deduct money from sender
                    cur.execute("""
                        UPDATE accounts
                        SET balance = balance - %s
                        WHERE account_number = %s
                          AND balance >= %s
                        RETURNING account_id;
                    """, (amount, sender, amount))

                    sender_result = cur.fetchone()

                    if sender_result is None:
                        raise ValueError(
                            "Sender account not found or insufficient balance."
                        )

                    sender_id = sender_result[0]

                    # Add money to receiver
                    cur.execute("""
                        UPDATE accounts
                        SET balance = balance + %s
                        WHERE account_number = %s
                        RETURNING account_id;
                    """, (amount, receiver))

                    receiver_result = cur.fetchone()

                    if receiver_result is None:
                        raise ValueError("Receiver account not found.")

                    receiver_id = receiver_result[0]

                    # Save transaction record
                    cur.execute("""
                        INSERT INTO transactions (
                            sender_account_id,
                            receiver_account_id,
                            amount,
                            idempotency_key,
                            status
                        )
                        VALUES (%s, %s, %s, %s, %s);
                    """, (
                        sender_id,
                        receiver_id,
                        amount,
                        idempotency_key,
                        "COMPLETED"
                    ))

            print("\nTransfer completed successfully!")
            print("Amount:", amount)
            print("From:", sender)
            print("To:", receiver)
            print("Idempotency Key:", idempotency_key)
            return

        except psycopg.errors.SerializationFailure:

            print(f"Serialization failure! Retry {attempt + 1}/5")
            time.sleep(1)

        except psycopg.errors.UniqueViolation:

            # Another request may have used the same key simultaneously
            existing = find_transaction(idempotency_key)

            if existing:
                print("Duplicate request! Transfer already processed.")
                print("Existing transaction:", existing[0])
                return

            raise

    raise RuntimeError("Transfer failed after 5 retry attempts.")


# Main application menu
def main():

    while True:

        print("\n===== Banking Transfer System =====")
        print("1. Show Accounts")
        print("2. Transfer Money")
        print("3. Exit")

        choice = input("Choose an option: ").strip()

        try:

            if choice == "1":

                show_accounts()

            elif choice == "2":

                sender = input("Enter sender account number: ").strip()
                receiver = input("Enter receiver account number: ").strip()

                amount = Decimal(
                    input("Enter transfer amount: ").strip()
                )

                key_input = input(
                    "Enter an existing Idempotency Key to retry "
                    "(or press Enter for a new request): "
                ).strip()

                if key_input:
                    request_key = uuid.UUID(key_input)
                else:
                    request_key = uuid.uuid4()

                transfer_money(
                    sender,
                    receiver,
                    amount,
                    request_key
                )

            elif choice == "3":

                print("Thank you for using Banking Transfer System!")
                break

            else:

                print("Invalid choice. Please try again.")

        except (ValueError, InvalidOperation) as e:
            print("Input error:", e)

        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()
