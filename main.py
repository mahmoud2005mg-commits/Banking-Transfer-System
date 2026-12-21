
import psycopg

DATABASE_CONFIG = {
    "host": "localhost",
    "dbname": "banking_db",
    "user": "root",
    "sslmode": "disable"
}

NODES = [26257, 26258, 26259]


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


try:
    conn = connect_to_database()

    with conn.cursor() as cur:
        cur.execute("SELECT 1;")
        print("Database test:", cur.fetchone()[0])

    conn.close()

except Exception as e:
    print("Connection failed:", e)
