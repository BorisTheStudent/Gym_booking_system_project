from db import get_connection

def get_all_books():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT * FROM books ORDER BY book_id"
        )
        books = cursor.fetchall()
        return books
    finally:
        cursor.close()
        connection.close()