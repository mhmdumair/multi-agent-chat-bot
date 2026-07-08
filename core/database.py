import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    """
    Establishes and returns a connection to the local MySQL database
    using credentials from the environment variables.
    """
    try:
        connection = mysql.connector.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASS", ""),
            database=os.environ.get("DB_NAME", "telecom_db")
        )
        return connection
    except mysql.connector.Error as e:
        print(f"Database Connection Error: {e}")
        return None
