
# Name: Robert Cuevas
# Date: December 9, 2026
# Course: CSD-310
# Assignment: Case Study Project - Milestone 3
# Group: Red Group
# Members: Walter Jacobo, Francisco Villa,
#          Andres Chavarria, Robert Cuevas
# Purpose: Generate business reports for Bacchus Winery.

import os
from getpass import getpass

import mysql.connector
from mysql.connector import Error


DATABASE = "bacchus_winery_m9"
REPORT_YEAR = 2026


# Execute a report query and display the results in a table.
def display_report(cursor, title, query, parameters=()):
    cursor.execute(query, parameters)
    records = cursor.fetchall()
    columns = cursor.column_names

    print("\n" + "=" * 80)
    print(title)
    print(f"Reporting Year: {REPORT_YEAR}")
    print("=" * 80)

    if not records:
        print("No records found.")
        return

    # Format missing values without treating them as zero.
    rows = [
        [
            "Not recorded" if value is None else str(value)
            for value in record
        ]
        for record in records
    ]

    # Calculate column widths.
    widths = [
        max(len(column), max(len(row[i]) for row in rows))
        for i, column in enumerate(columns)
    ]

    print(" | ".join(
        column.ljust(width)
        for column, width in zip(columns, widths)
    ))

    print("-+-".join("-" * width for width in widths))

    for row in rows:
        print(" | ".join(
            value.ljust(width)
            for value, width in zip(row, widths)
        ))

    print(f"\nRecords displayed: {len(records)}")


# Report 1: Evaluate supplier delivery performance.
def supplier_delivery_report(cursor):
    query = """
        SELECT
            DATE_FORMAT(so.expected_delivery, '%Y-%m')
                AS `Month`,
            s.supplier_name AS `Supplier`,
            so.expected_delivery AS `Expected`,
            sd.actual_delivery_date AS `Actual`,
            DATEDIFF(
                sd.actual_delivery_date,
                so.expected_delivery
            ) AS `Days`,
            CASE
                WHEN sd.actual_delivery_date IS NULL
                    THEN 'Not Received'
                WHEN sd.actual_delivery_date > so.expected_delivery
                    THEN 'Late'
                WHEN sd.actual_delivery_date < so.expected_delivery
                    THEN 'Early'
                ELSE 'On Time'
            END AS `Performance`
        FROM supply_order AS so
        INNER JOIN supplier AS s
            ON so.supplier_id = s.supplier_id
        LEFT JOIN supplier_delivery AS sd
            ON so.supply_order_id = sd.supply_order_id
        WHERE YEAR(so.expected_delivery) = %s
        ORDER BY so.expected_delivery, s.supplier_name;
    """

    display_report(
        cursor,
        "REPORT 1: SUPPLIER DELIVERY PERFORMANCE",
        query,
        (REPORT_YEAR,)
    )


# Report 2: Evaluate wine orders and distributor activity.
def wine_sales_report(cursor):
    query = """
        SELECT
            w.wine_name AS `Wine`,
            COALESCE(SUM(o.quantity), 0)
                AS `Ordered`,
            COALESCE(SUM(
                CASE
                    WHEN o.order_status = 'Delivered'
                        THEN o.quantity
                    ELSE 0
                END
            ), 0) AS `Delivered`,
            COALESCE(SUM(o.quantity * o.unit_price), 0)
                AS `Order Value`,
            COALESCE(
                GROUP_CONCAT(
                    DISTINCT o.distributor_name
                    ORDER BY o.distributor_name
                    SEPARATOR ', '
                ),
                'No orders recorded'
            ) AS `Distributors`
        FROM wine AS w
        LEFT JOIN (
            SELECT
                soi.wine_id,
                soi.quantity,
                soi.unit_price,
                so.order_status,
                d.distributor_name
            FROM sales_order_item AS soi
            INNER JOIN sales_order AS so
                ON soi.sales_order_id = so.sales_order_id
            INNER JOIN distributor AS d
                ON so.distributor_id = d.distributor_id
            WHERE YEAR(so.order_date) = %s
              AND so.order_status IN (
                  'Delivered', 'Shipped', 'Processing'
              )
        ) AS o
            ON w.wine_id = o.wine_id
        GROUP BY w.wine_id, w.wine_name
        ORDER BY `Ordered` DESC, w.wine_name;
    """

    display_report(
        cursor,
        "REPORT 2: WINE SALES AND DISTRIBUTION",
        query,
        (REPORT_YEAR,)
    )


# Report 3: Calculate employee hours for each quarter.
def employee_hours_report(cursor):
    query = """
        SELECT
            e.employee_id AS `ID`,
            CONCAT(e.first_name, ' ', e.last_name)
                AS `Employee`,

            SUM(CASE
                WHEN QUARTER(eh.work_date) = 1
                    THEN eh.hours_worked
            END) AS `Q1`,

            SUM(CASE
                WHEN QUARTER(eh.work_date) = 2
                    THEN eh.hours_worked
            END) AS `Q2`,

            SUM(CASE
                WHEN QUARTER(eh.work_date) = 3
                    THEN eh.hours_worked
            END) AS `Q3`,

            SUM(CASE
                WHEN QUARTER(eh.work_date) = 4
                    THEN eh.hours_worked
            END) AS `Q4`,

            SUM(eh.hours_worked) AS `Total Hours`

        FROM employee AS e
        LEFT JOIN employee_hours AS eh
            ON e.employee_id = eh.employee_id
            AND YEAR(eh.work_date) = %s

        GROUP BY
            e.employee_id,
            e.first_name,
            e.last_name

        ORDER BY e.employee_id;
    """

    display_report(
        cursor,
        "REPORT 3: QUARTERLY EMPLOYEE HOURS",
        query,
        (REPORT_YEAR,)
    )


# Connect to MySQL and execute all three business reports.
def main():
    user = (
        os.getenv("MYSQL_USER")
        or input("MySQL username [root]: ").strip()
        or "root"
    )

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
            database=DATABASE
        )

        # Use a read-only transaction to protect existing records.
        connection.start_transaction(readonly=True)

        cursor = connection.cursor()

        print("\nConnected to bacchus_winery_m9")

        supplier_delivery_report(cursor)
        wine_sales_report(cursor)
        employee_hours_report(cursor)

        print("\nAll three reports completed successfully.")

    except Error as exc:
        print(f"\nDatabase error: {exc}")
        raise SystemExit(1)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.rollback()
            connection.close()
            print("Database connection closed.")


if __name__ == "__main__":
    main()
