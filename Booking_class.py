from db import get_connection

def get_all_books():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT * FROM members"
        )
        results = cursor.fetchall()
        return results
    finally:
        cursor.close()
        connection.close()