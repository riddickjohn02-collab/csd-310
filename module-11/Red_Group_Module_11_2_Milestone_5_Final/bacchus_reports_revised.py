"""CSD310 Module 10.1 | Red Group | Bacchus Winery Milestone #3.
Four decision-support reports using the existing bacchus_winery_m9 database.
Read-only: this file does not create, update, or delete database records.
Sample data are fictional and reports should be interpreted accordingly.
"""
import os
from getpass import getpass
import mysql.connector
from mysql.connector import Error

DATABASE = "bacchus_winery_m9"
REPORTS = [
    (
        "REPORT 1 - SUPPLIER DELIVERY PERFORMANCE",
        "Shows on-time, early, and late deliveries by supplier so the winery can review supplier reliability.",
        """SELECT s.supplier_name AS Supplier,
                  COUNT(d.delivery_id) AS Deliveries,
                  SUM(CASE WHEN d.actual_delivery_date <= o.expected_delivery THEN 1 ELSE 0 END) AS On_Time_Or_Early,
                  SUM(CASE WHEN d.actual_delivery_date > o.expected_delivery THEN 1 ELSE 0 END) AS Late,
                  ROUND(100.0 * SUM(CASE WHEN d.actual_delivery_date <= o.expected_delivery THEN 1 ELSE 0 END)
                        / NULLIF(COUNT(d.delivery_id), 0), 1) AS On_Time_Pct
           FROM supplier AS s
           JOIN supply_order AS o ON o.supplier_id = s.supplier_id
           JOIN supplier_delivery AS d ON d.supply_order_id = o.supply_order_id
           WHERE d.actual_delivery_date IS NOT NULL
           GROUP BY s.supplier_id, s.supplier_name
           ORDER BY On_Time_Pct ASC, s.supplier_name"""
    ),
    (
        "REPORT 2 - WINE SALES BY WINE AND DISTRIBUTOR",
        "Lists bottles ordered and estimated sales by wine and distributor to compare sales performance.",
        """SELECT w.wine_name AS Wine,
                  d.distributor_name AS Distributor,
                  SUM(i.quantity) AS Bottles_Ordered,
                  ROUND(SUM(i.quantity * i.unit_price), 2) AS Order_Value
           FROM sales_order_item AS i
           JOIN wine AS w ON w.wine_id = i.wine_id
           JOIN sales_order AS o ON o.sales_order_id = i.sales_order_id
           JOIN distributor AS d ON d.distributor_id = o.distributor_id
           GROUP BY w.wine_id, w.wine_name, d.distributor_id, d.distributor_name
           ORDER BY Order_Value DESC, w.wine_name"""
    ),
    (
        "REPORT 3 - SUPPLY INVENTORY AND REORDER LEVELS",
        "Compares current supply stock with reorder levels to identify items that may need purchasing.",
        """SELECT i.item_name AS Supply_Item,
                  s.supplier_name AS Supplier,
                  i.quantity_in_stock AS Stock,
                  i.reorder_level AS Reorder_Level,
                  CASE WHEN i.quantity_in_stock <= i.reorder_level THEN 'REORDER' ELSE 'OK' END AS Status
           FROM supply_item AS i
           JOIN supplier AS s ON s.supplier_id = i.supplier_id
           ORDER BY CASE WHEN i.quantity_in_stock <= i.reorder_level THEN 0 ELSE 1 END,
                    i.item_name"""
    ),
    (
        "REPORT 4 - EMPLOYEE HOURS BY QUARTER",
        "Summarizes recorded hours by employee and calendar quarter for workforce planning.",
        """SELECT CONCAT(e.first_name, ' ', e.last_name) AS Employee,
                  CONCAT(YEAR(h.work_date), '-Q', QUARTER(h.work_date)) AS Quarter,
                  COUNT(*) AS Recorded_Days,
                  ROUND(SUM(h.hours_worked), 2) AS Hours_Recorded
           FROM employee_hours AS h
           JOIN employee AS e ON e.employee_id = h.employee_id
           GROUP BY e.employee_id, e.first_name, e.last_name,
                    CONCAT(YEAR(h.work_date), '-Q', QUARTER(h.work_date))
           ORDER BY Quarter, Employee"""
    ),
]

def show_report(cursor, title, description, query):
    cursor.execute(query)
    rows = cursor.fetchall()
    headers = [column[0] for column in cursor.description]
    values = [["NULL" if value is None else str(value) for value in row] for row in rows]
    #calculate totals for Report 2
    if title.startswith("REPORT 2 -"):
        total_bottles = sum(row[2] for row in rows)
        total_value = sum(row[3] for row in rows)

        values.append([
            "TOTAL",
            "",
            str(total_bottles),
            f"${total_value:,.2f}"
        ])
    widths = [max(len(header), *(len(row[i]) for row in values)) if values else len(header)
              for i, header in enumerate(headers)]
    line = " | ".join(f"{{:<{width}}}" for width in widths)
    print("\n" + "=" * max(70, sum(widths) + 3 * (len(widths) - 1)))
    print(title)
    print(description)
    print("-" * max(70, sum(widths) + 3 * (len(widths) - 1)))
    print(line.format(*headers))
    print("-" * max(70, sum(widths) + 3 * (len(widths) - 1)))
    for row in values:
        print(line.format(*row))
    print(f"Rows returned: {len(rows)}")

def main():
    user = os.getenv("MYSQL_USER") or input("MySQL username [root]: ").strip() or "root"
    password = os.getenv("MYSQL_PASSWORD")
    if password is None:
        password = getpass("MySQL password (not displayed): ")
    connection = None
    cursor = None
    try:
        connection = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"), user=user,
            password=password, database=DATABASE)
        cursor = connection.cursor()
        print(f"Connected to {DATABASE} | Red Group | Module 10.1 Milestone #3")
        for title, description, query in REPORTS:
            show_report(cursor, title, description, query)
        print("\nFinished displaying all 4 reports.")
    except Error as exc:
        print(f"Database error: {exc}")
        return 1
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
