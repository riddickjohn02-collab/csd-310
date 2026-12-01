
# Robert Cuevas
# November 28, 2026
# Assignment 7.2 - Movies: Update & Deletes
# Purpose: Insert, update, delete, and display movie records
# using Python and a MySQL database.

import mysql.connector
from mysql.connector import errorcode
from dotenv import dotenv_values
from pathlib import Path


# Load database connection settings.
secrets = dotenv_values(Path(__file__).with_name(".env"))

config = {
    "user": secrets["USER"],
    "password": secrets["PASSWORD"],
    "host": secrets["HOST"],
    "database": secrets["DATABASE"],
    "raise_on_warnings": True
}


# Display film information using two inner joins.
def show_films(cursor, title):
    cursor.execute("""
        SELECT film_name AS Name,
               film_director AS Director,
               genre_name AS Genre,
               studio_name AS Studio
        FROM film
        INNER JOIN genre ON film.genre_id = genre.genre_id
        INNER JOIN studio ON film.studio_id = studio.studio_id
        ORDER BY film_id
    """)

    films = cursor.fetchall()

    print("\n-- {} --".format(title))

    # Iterate through the film records and display the results.
    for film in films:
        print("Film Name: {}".format(film[0]))
        print("Director: {}".format(film[1]))
        print("Genre Name: {}".format(film[2]))
        print("Studio Name: {}".format(film[3]))
        print()


db = None
cursor = None

try:
    # Connect to the movies database.
    db = mysql.connector.connect(**config)
    cursor = db.cursor()

    print("Connected to the MySQL movies database.")

    # Display the original film records.
    show_films(cursor, "DISPLAYING FILMS")

    # Insert The Martian into the film table.
    cursor.execute("""
        INSERT INTO film
        (film_name, film_releaseDate, film_runtime,
         film_director, studio_id, genre_id)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, ("The Martian", "2015", 144, "Ridley Scott", 1, 2))

    # Display the films after inserting the new record.
    show_films(cursor, "DISPLAYING FILMS AFTER INSERT")

    # Update Alien's genre from SciFi to Horror.
    cursor.execute("""
        UPDATE film
        SET genre_id = 1
        WHERE film_id = 2 AND film_name = 'Alien'
    """)

    # Display the films after updating Alien.
    show_films(
        cursor,
        "DISPLAYING FILMS AFTER UPDATE - Changed Alien to Horror"
    )

    # Delete Gladiator from the film table.
    cursor.execute("""
        DELETE FROM film
        WHERE film_id = 1 AND film_name = 'Gladiator'
    """)

    # Display the remaining films after the deletion.
    show_films(cursor, "DISPLAYING FILMS AFTER DELETE")

    # Save the database changes.
    db.commit()

    print("All database operations completed successfully.")

except mysql.connector.Error as err:
    # Undo uncommitted changes if a database error occurs.
    if db is not None:
        db.rollback()

    if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
        print("Invalid username or password.")
    elif err.errno == errorcode.ER_BAD_DB_ERROR:
        print("The database does not exist.")
    else:
        print(err)

finally:
    # Close the cursor and database connection.
    if cursor is not None:
        cursor.close()

    if db is not None and db.is_connected():
        db.close()
        print("\nDatabase connection closed.")
