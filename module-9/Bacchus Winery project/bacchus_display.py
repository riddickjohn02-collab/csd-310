"""CSD310 Module 9.1: print every Bacchus Winery database table.
Red Group: Walter Jacobo, Francisco Villa, Andres Chavarria, Robert Cuevas.
Run bacchus_winery.sql in MySQL first, then run this script.
"""
import os
from getpass import getpass
import mysql.connector
from mysql.connector import Error

DATABASE = "bacchus_winery_m9"
TABLES = [
    "employee", "supplier", "supply_item", "supply_order",
    "supply_order_item", "supplier_delivery", "wine", "distributor",
    "sales_order", "sales_order_item", "shipment", "employee_hours",
]


def main():
    user = os.getenv("MYSQL_USER") or input("MySQL username [root]: ").strip() or "root"
    password = os.getenv("MYSQL_PASSWORD")
    if password is None:
        password = getpass("MySQL password (not displayed): ")
    connection = None
    cursor = None
    try:
        connection = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            user=user,
            password=password,
            database=DATABASE,
        )
        cursor = connection.cursor()
        print(f"\nConnected to {DATABASE}")
        for table in TABLES:
            cursor.execute(f"SELECT * FROM `{table}`")
            rows = cursor.fetchall()
            column_names = [column[0] for column in cursor.description]
            print("\n" + "=" * 70)
            print(f"TABLE: {table} ({len(rows)} records)")
            print("=" * 70)
            print(" | ".join(column_names))
            for row in rows:
                print(" | ".join("NULL" if value is None else str(value) for value in row))
        print("\nFinished displaying all 12 tables.")
    except Error as exc:
        print(f"Database error: {exc}")
        print("Check that MySQL is running and bacchus_winery.sql has been executed.")
        raise SystemExit(1)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()
