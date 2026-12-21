
import psycopg
from concurrent.futures import ThreadPoolExecutor

CONFIG = {
    "host": "localhost",
    "port": 26257,
    "dbname": "banking_db",
    "user": "root",
    "sslmode": "disable"
}


def insert_account(number):
    try:
        with psycopg.connect(**CONFIG) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO accounts
                    (account_number, owner_name, balance)
                    VALUES (%s, %s, %s)
                """, (f"TEST{number}", f"Test User {number}", 1000))

        return f"Account TEST{number}: Success"

    except Exception as e:
        return f"Account TEST{number}: Failed - {e}"


print("Starting concurrent insertions...")

with ThreadPoolExecutor(max_workers=10) as executor:
    results = list(executor.map(insert_account, range(1, 11)))

for result in results:
    print(result)

print("\nConcurrent test finished!")
