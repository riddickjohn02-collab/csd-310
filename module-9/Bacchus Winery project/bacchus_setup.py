"""CSD310 Module 9.1: Bacchus Winery Milestone 2 setup.
Red Group: Walter Jacobo, Francisco Villa, Andres Chavarria, Robert Cuevas.
Proposed revision for team approval. All sample data are fictional.
Initialize an empty database only; never overwrite or reset existing tables.
Run without concurrent database writers. MySQL DDL commits implicitly, so a
failed first setup can leave empty/partial tables; review manually, do not reset.
"""
import argparse
import os
from getpass import getpass

EXPECTED_COUNTS = {'employee': 10, 'supplier': 3, 'supply_item': 6, 'supply_order': 6, 'supply_order_item': 6, 'supplier_delivery': 6, 'wine': 6, 'distributor': 6, 'sales_order': 6, 'sales_order_item': 6, 'shipment': 6, 'employee_hours': 12}

CREATE_STATEMENTS = [
    """CREATE TABLE employee (
 employee_id INT PRIMARY KEY,
 first_name VARCHAR(50) NOT NULL,
 last_name VARCHAR(50) NOT NULL,
 job_title VARCHAR(100) NOT NULL,
 department VARCHAR(50) NOT NULL,
 manager_id INT NULL,
 hourly_rate DECIMAL(8,2) NULL,
 CONSTRAINT fk_employee_manager FOREIGN KEY (manager_id) REFERENCES employee(employee_id)
) ENGINE=InnoDB""",
    """CREATE TABLE supplier (
 supplier_id INT PRIMARY KEY,
 supplier_name VARCHAR(100) NOT NULL,
 contact_email VARCHAR(100),
 phone VARCHAR(20),
 supply_category VARCHAR(100)
) ENGINE=InnoDB""",
    """CREATE TABLE supply_item (
 supply_item_id INT PRIMARY KEY,
 supplier_id INT NOT NULL,
 item_name VARCHAR(100) NOT NULL,
 quantity_in_stock INT NOT NULL DEFAULT 0,
 reorder_level INT NOT NULL DEFAULT 0,
 unit_cost DECIMAL(10,2) NOT NULL,
 CONSTRAINT fk_supply_item_supplier FOREIGN KEY (supplier_id) REFERENCES supplier(supplier_id),
 CONSTRAINT ck_supply_stock CHECK (quantity_in_stock >= 0),
 CONSTRAINT ck_supply_reorder CHECK (reorder_level >= 0)
) ENGINE=InnoDB""",
    """CREATE TABLE supply_order (
 supply_order_id INT PRIMARY KEY,
 supplier_id INT NOT NULL,
 order_date DATE NOT NULL,
 expected_delivery DATE NOT NULL,
 order_status VARCHAR(30) NOT NULL,
 CONSTRAINT fk_supply_order_supplier FOREIGN KEY (supplier_id) REFERENCES supplier(supplier_id)
) ENGINE=InnoDB""",
    """CREATE TABLE supply_order_item (
 supply_order_item_id INT PRIMARY KEY,
 supply_order_id INT NOT NULL,
 supply_item_id INT NOT NULL,
 quantity_ordered INT NOT NULL,
 unit_price DECIMAL(10,2) NOT NULL,
 CONSTRAINT fk_soi_order FOREIGN KEY (supply_order_id) REFERENCES supply_order(supply_order_id),
 CONSTRAINT fk_soi_item FOREIGN KEY (supply_item_id) REFERENCES supply_item(supply_item_id),
 CONSTRAINT uq_order_supply_item UNIQUE (supply_order_id, supply_item_id),
 CONSTRAINT ck_supply_qty CHECK (quantity_ordered > 0)
) ENGINE=InnoDB""",
    """CREATE TABLE supplier_delivery (
 delivery_id INT PRIMARY KEY,
 supply_order_id INT NOT NULL UNIQUE,
 actual_delivery_date DATE,
 delivery_status VARCHAR(30) NOT NULL,
 CONSTRAINT fk_delivery_order FOREIGN KEY (supply_order_id) REFERENCES supply_order(supply_order_id)
) ENGINE=InnoDB""",
    """CREATE TABLE wine (
 wine_id INT PRIMARY KEY,
 wine_name VARCHAR(100) NOT NULL,
 wine_type VARCHAR(50) NOT NULL,
 vintage_year INT NOT NULL,
 bottle_price DECIMAL(10,2) NOT NULL,
 bottles_in_stock INT NOT NULL DEFAULT 0,
 CONSTRAINT ck_wine_stock CHECK (bottles_in_stock >= 0)
) ENGINE=InnoDB""",
    """CREATE TABLE distributor (
 distributor_id INT PRIMARY KEY,
 distributor_name VARCHAR(100) NOT NULL,
 contact_name VARCHAR(100),
 email VARCHAR(100),
 phone VARCHAR(20)
) ENGINE=InnoDB""",
    """CREATE TABLE sales_order (
 sales_order_id INT PRIMARY KEY,
 distributor_id INT NOT NULL,
 order_date DATE NOT NULL,
 order_status VARCHAR(30) NOT NULL,
 CONSTRAINT fk_sales_order_distributor FOREIGN KEY (distributor_id) REFERENCES distributor(distributor_id)
) ENGINE=InnoDB""",
    """CREATE TABLE sales_order_item (
 sales_order_item_id INT PRIMARY KEY,
 sales_order_id INT NOT NULL,
 wine_id INT NOT NULL,
 quantity INT NOT NULL,
 unit_price DECIMAL(10,2) NOT NULL,
 CONSTRAINT fk_sales_item_order FOREIGN KEY (sales_order_id) REFERENCES sales_order(sales_order_id),
 CONSTRAINT fk_sales_item_wine FOREIGN KEY (wine_id) REFERENCES wine(wine_id),
 CONSTRAINT uq_sales_order_wine UNIQUE (sales_order_id, wine_id),
 CONSTRAINT ck_sales_qty CHECK (quantity > 0)
) ENGINE=InnoDB""",
    """CREATE TABLE shipment (
 shipment_id INT PRIMARY KEY,
 sales_order_id INT NOT NULL UNIQUE,
 ship_date DATE,
 delivery_date DATE,
 tracking_number VARCHAR(50) UNIQUE,
 shipment_status VARCHAR(30) NOT NULL,
 CONSTRAINT fk_shipment_order FOREIGN KEY (sales_order_id) REFERENCES sales_order(sales_order_id)
) ENGINE=InnoDB""",
    """CREATE TABLE employee_hours (
 hours_id INT PRIMARY KEY,
 employee_id INT NOT NULL,
 work_date DATE NOT NULL,
 hours_worked DECIMAL(5,2) NOT NULL,
 CONSTRAINT fk_hours_employee FOREIGN KEY (employee_id) REFERENCES employee(employee_id),
 CONSTRAINT ck_hours_worked CHECK (hours_worked >= 0 AND hours_worked <= 24)
) ENGINE=InnoDB""",
]

INSERT_STATEMENTS = [
    """INSERT INTO employee VALUES
(1,'Stan','Bacchus','Owner','Management',NULL,NULL),
(2,'Davis','Bacchus','Owner','Management',NULL,NULL),
(3,'Janet','Collins','Finance Manager','Finance',1,35.00),
(4,'Roz','Murphy','Marketing Manager','Marketing',2,32.00),
(5,'Henry','Doyle','Production Manager','Production',1,36.00),
(6,'Maria','Costanza','Distribution Manager','Distribution',2,33.00),
(7,'Bob','Ulrich','Assistant','Administration',1,23.00),
(8,'James','Wilson','Production Worker','Production',5,21.00),
(9,'Sarah','Johnson','Marketing Assistant','Marketing',4,22.00),
(10,'Michael','Brown','Production Worker','Production',5,20.00)""",
    """INSERT INTO supplier VALUES
(1,'Bottle and Cork Supply','orders@bottlecork.example','555-0101','Bottles and Corks'),
(2,'Wine Packaging Supply','sales@winepackaging.example','555-0102','Labels and Boxes'),
(3,'Winery Equipment Supply','support@wineryequipment.example','555-0103','Vats and Tubing')""",
    """INSERT INTO supply_item VALUES
(1,1,'Glass Wine Bottles',5000,1000,1.25),
(2,1,'Natural Corks',6000,1000,0.35),
(3,2,'Merlot Labels',3000,500,0.15),
(4,2,'Shipping Boxes',800,200,2.50),
(5,3,'Stainless Steel Vats',8,2,1200.00),
(6,3,'Food Grade Tubing',150,50,12.00)""",
    """INSERT INTO supply_order VALUES
(1,1,'2026-01-05','2026-01-12','Delivered'),
(2,2,'2026-02-02','2026-02-09','Delivered'),
(3,3,'2026-03-03','2026-03-12','Delivered'),
(4,1,'2026-04-07','2026-04-14','Delivered'),
(5,2,'2026-05-04','2026-05-11','Delivered'),
(6,3,'2026-06-01','2026-06-10','Delivered')""",
    """INSERT INTO supply_order_item VALUES
(1,1,1,2000,1.25),(2,2,3,1500,0.15),(3,3,5,2,1200.00),
(4,4,2,2500,0.35),(5,5,4,300,2.50),(6,6,6,75,12.00)""",
    """INSERT INTO supplier_delivery VALUES
(1,1,'2026-01-12','On Time'),(2,2,'2026-02-11','Late'),
(3,3,'2026-03-12','On Time'),(4,4,'2026-04-15','Late'),
(5,5,'2026-05-11','On Time'),(6,6,'2026-06-09','Early')""",
    """INSERT INTO wine VALUES
(1,'Bacchus Merlot','Merlot',2023,24.99,1800),
(2,'Bacchus Cabernet','Cabernet',2022,29.99,1500),
(3,'Bacchus Chablis','Chablis',2024,22.99,1200),
(4,'Bacchus Chardonnay','Chardonnay',2023,25.99,1600),
(5,'Reserve Merlot','Merlot',2021,39.99,650),
(6,'Reserve Cabernet','Cabernet',2020,44.99,500)""",
    """INSERT INTO distributor VALUES
(1,'Texas Wine Distributors','John Parker','john@texaswine.example','555-0201'),
(2,'Hill Country Wine Supply','Lisa Green','lisa@hillcountry.example','555-0202'),
(3,'Southern Beverage Group','David Harris','david@southern.example','555-0203'),
(4,'Lone Star Distribution','Amy Scott','amy@lonestar.example','555-0204'),
(5,'Central Wine Merchants','Chris Adams','chris@centralwine.example','555-0205'),
(6,'Premier Wine Partners','Emily Clark','emily@premierwine.example','555-0206')""",
    """INSERT INTO sales_order VALUES
(1,1,'2026-07-01','Delivered'),(2,2,'2026-07-05','Delivered'),
(3,3,'2026-07-10','Delivered'),(4,4,'2026-08-02','Delivered'),
(5,5,'2026-08-12','Shipped'),(6,6,'2026-08-20','Processing')""",
    """INSERT INTO sales_order_item VALUES
(1,1,1,100,24.99),(2,2,2,80,29.99),(3,3,3,120,22.99),
(4,4,4,95,25.99),(5,5,5,40,39.99),(6,6,6,30,44.99)""",
    """INSERT INTO shipment VALUES
(1,1,'2026-07-02','2026-07-05','BW10001','Delivered'),
(2,2,'2026-07-06','2026-07-09','BW10002','Delivered'),
(3,3,'2026-07-11','2026-07-14','BW10003','Delivered'),
(4,4,'2026-08-03','2026-08-06','BW10004','Delivered'),
(5,5,'2026-08-13',NULL,'BW10005','In Transit'),
(6,6,NULL,NULL,NULL,'Pending')""",
    """INSERT INTO employee_hours VALUES
(1,8,'2026-01-12',8.00),(2,9,'2026-02-09',7.50),
(3,10,'2026-03-16',8.00),(4,8,'2026-04-13',8.00),
(5,9,'2026-05-11',7.00),(6,10,'2026-06-15',8.50),
(7,8,'2026-07-13',8.00),(8,9,'2026-08-10',8.00),
(9,10,'2026-09-14',8.00),(10,8,'2026-10-12',8.00),
(11,9,'2026-11-09',7.50),(12,10,'2026-11-16',8.00)""",
]

def initialize(cursor):
    """Create and seed an empty database; read only if tables already exist."""
    cursor.execute("SHOW FULL TABLES")
    existing = {row[0] for row in cursor.fetchall()}
    if existing:
        if existing != set(EXPECTED_COUNTS):
            raise RuntimeError("Existing database has unexpected or missing tables. "
                               "No tables or records were changed.")
        print("Existing database detected. Setup skipped; no records changed.")
        for table, expected in EXPECTED_COUNTS.items():
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            count = cursor.fetchone()[0]
            print(f"{table}: {count} records (original sample: {expected})")
        print("Counts are informational; existing schema and contents are not certified.")
        return False

    for statement in CREATE_STATEMENTS:
        cursor.execute(statement)
    cursor.execute("START TRANSACTION")
    for statement in INSERT_STATEMENTS:
        cursor.execute(statement)
    for table, expected in EXPECTED_COUNTS.items():
        cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
        count = cursor.fetchone()[0]
        if count != expected:
            raise RuntimeError(f"{table}: expected {expected}, found {count}")
        print(f"{table}: {count} records")
    return True


def main():
    import mysql.connector
    parser = argparse.ArgumentParser(description="Initialize an empty Bacchus database.")
    parser.add_argument("--database", choices=["bacchus_winery_m9", "bacchus_winery_m9_test"],
                        default="bacchus_winery_m9")
    args = parser.parse_args()
    user = os.getenv("MYSQL_USER") or input("MySQL username [root]: ").strip() or "root"
    password = os.getenv("MYSQL_PASSWORD")
    if password is None:
        password = getpass("MySQL password (not displayed): ")
    connection = cursor = None
    try:
        connection = mysql.connector.connect(host=os.getenv("MYSQL_HOST", "localhost"),
                                             user=user, password=password, autocommit=False)
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{args.database}`")
        cursor.execute(f"USE `{args.database}`")
        if initialize(cursor):
            connection.commit()
            print("Setup completed: 12 tables and 79 sample records committed.")
        else:
            print("Existing database preserved. No setup changes made.")
        return 0
    except (mysql.connector.Error, RuntimeError) as exc:
        if connection is not None:
            connection.rollback()
        print(f"Setup stopped: {exc}")
        print("Uncommitted inserts rolled back if possible; created tables may remain.")
        return 1
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
