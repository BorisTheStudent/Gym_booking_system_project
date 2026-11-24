import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["MYSQL_PASSWORD"],
        database="gym_db",
        auth_plugin='mysql_native_password'
    )


#Tested the connect, it's works
"""
conn = get_connection()

mycursor = conn.cursor()

mycursor.execute("SELECT * FROM members")

# This SQL statement selects all data from the CUSTOMER table.
result = mycursor.fetchall()

# Printing all records or rows from the table.
# It returns a result set. 
for all in result:
  print(all)
"""


