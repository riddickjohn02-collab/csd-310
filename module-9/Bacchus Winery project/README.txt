CSD310 Module 9.1 — Red Group — Bacchus Winery Milestone #2
Team: Walter Jacobo, Francisco Villa, Andres Chavarria, Robert Cuevas

FILES
- Red_Group_Milestone_2_Bacchus_Final.docx: revised ERD and actual output screenshots from Walter's MySQL/Python run
- bacchus_erd.png: ERD image showing all 12 tables and employee-manager relationship
- bacchus_winery.sql: Robert's non-destructive SQL initialization for an empty database
- bacchus_setup.py: Robert's Python initialization script (safe skip on existing complete database)
- test_setup.py: unit tests for Python initialization (mocked; no MySQL server used)
- bacchus_display.py: Python script to display all records from the 12 tables
- bacchus_erd.dot: editable diagram source

DEPENDENCY: pip install mysql-connector-python
DATABASE: bacchus_winery_m9, locally hosted MySQL 8

HOW TO RUN (on your own MySQL instance):
1) Use a MySQL account with database creation permissions.
2) For an EMPTY database, run ONE of the setup options:
   a) python bacchus_setup.py  (prompts for username and hidden password)
   b) Run bacchus_winery.sql in MySQL client / Workbench as a complete script.
3) If the database already contains tables, do NOT rerun the original destructive SQL from prior drafts.
   Robert's updated Python setup skips existing complete databases. The revised SQL skips setup when any table exists.
4) Run python bacchus_display.py and provide MySQL credentials at its prompts.
5) Optional unit checks: python -m unittest -v test_setup.py

All inserted contact details and business data are fictional examples. The existing Word screenshots show the successful earlier execution, not a fresh execution of Robert's revised scripts. The revised setup code was unit-tested with mocks; its MySQL initialization path was not verified against a live database in this package build.

MySQL DDL commits implicitly. A partial setup failure can leave tables behind; inspect manually rather than forcibly resetting existing data. Do not include passwords, .env, or login credentials in GitHub or assignments.
