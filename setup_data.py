import sqlite3
import json
from pathlib import Path

DB_PATH = "finance.db"
OUTPUT_JSON_PATH = Path("frontend/public/data/data_report.json")


def create_connection(db_path: str) -> sqlite3.Connection:
    # Create and return a SQLite connection
    conn = sqlite3.connect(db_path)
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    # Create categories and transactions tables if they do not exist
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            monthly_budget REAL NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            description TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories (id)
        );
    """)

    conn.commit()


def seed_data(conn: sqlite3.Connection) -> None:
    # Insert sample categories and transactions if tables are empty, to always have data to display
    cursor = conn.cursor()

    # Seed categories
    cursor.execute("SELECT COUNT(*) FROM categories;")
    (count_categories,) = cursor.fetchone()
    if count_categories == 0:
        categories = [
            ("Groceries", 400.0),
            ("Rent", 1200.0),
            ("Utilities", 200.0),
            ("Entertainment", 250.0),
            ("Transport", 150.0),
        ]
        cursor.executemany(
            "INSERT INTO categories (name, monthly_budget) VALUES (?, ?);",
            categories,
        )

    # Seed transactions
    cursor.execute("SELECT COUNT(*) FROM transactions;")
    (count_transactions,) = cursor.fetchone()
    if count_transactions == 0:
        # Sample transactions
        transactions = [
            (75.50, "2026-02-01", "Supermarket", 1),       # Groceries
            (45.20, "2026-02-03", "Groceries top-up", 1),
            (1200.00, "2026-02-01", "Monthly rent", 2),    # Rent
            (60.00, "2026-02-05", "Electricity bill", 3),  # Utilities
            (45.00, "2026-02-07", "Internet bill", 3),
            (30.00, "2026-02-02", "Cinema", 4),            # Entertainment
            (25.00, "2026-02-10", "Streaming subscription", 4),
            (15.00, "2026-02-04", "Bus card recharge", 5), # Transport
            (20.00, "2026-02-08", "Taxi", 5),
            (35.00, "2026-02-12", "Dinner out", 4),
        ]
        cursor.executemany(
            """
            INSERT INTO transactions (amount, date, description, category_id)
            VALUES (?, ?, ?, ?);
            """,
            transactions,
        )

    conn.commit()


def run_analytics_query(conn: sqlite3.Connection) -> list[dict]:
    """
    Run an intermediate SQL query using:
    - INNER JOIN
    - GROUP BY
    - HAVING
    - Aggregation functions (SUM, AVG)

    The query calculates:
    - Total spent per category
    - Remaining budget
    - Budget usage percentage
    """
    cursor = conn.cursor()

    query = """
        SELECT
            c.id AS category_id,
            c.name AS category_name,
            c.monthly_budget,
            SUM(t.amount) AS total_spent,
            AVG(t.amount) AS avg_transaction_amount,
            (c.monthly_budget - SUM(t.amount)) AS remaining_budget,
            CASE
                WHEN c.monthly_budget = 0 THEN 0
                ELSE ROUND((SUM(t.amount) / c.monthly_budget) * 100, 2)
            END AS budget_usage_percentage
        FROM categories c
        INNER JOIN transactions t
            ON c.id = t.category_id
        GROUP BY c.id, c.name, c.monthly_budget
        HAVING SUM(t.amount) > 0
        ORDER BY budget_usage_percentage DESC;
    """

    cursor.execute(query)
    columns = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()

    results: list[dict] = []
    for row in rows:
        record = dict(zip(columns, row))
        results.append(record)

    return results


def export_to_json(data: list[dict], output_path: Path) -> None:
    # Export result to JSON -> frontend/public/data
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def main() -> None:
    # Main entry point: create DB, seed data, run query, export JSON
    conn = create_connection(DB_PATH)
    try:
        create_tables(conn)
        seed_data(conn)
        analytics_result = run_analytics_query(conn)
        export_to_json(analytics_result, OUTPUT_JSON_PATH)
        print(f"Exported analytics to {OUTPUT_JSON_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
