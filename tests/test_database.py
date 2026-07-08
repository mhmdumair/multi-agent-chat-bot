import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import get_db_connection

def test_connection():
    print("Testing Database Connection...\n")
    conn = get_db_connection()
    
    if conn and conn.is_connected():
        print("✅ Successfully connected to the MySQL database!")
        
        # Run a quick test query
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM customers LIMIT 1;")
            result = cursor.fetchone()
            if result:
                print(f"✅ Successfully fetched data from 'customers' table:")
                print(result)
            else:
                print("⚠️ Connected, but the 'customers' table is empty.")
        except Exception as e:
            print(f"❌ Error querying the database: {e}")
        finally:
            cursor.close()
            conn.close()
            print("\nConnection closed.")
    else:
        print("❌ Failed to connect to the database.")

if __name__ == "__main__":
    test_connection()
