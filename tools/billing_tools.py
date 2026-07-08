import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import get_db_connection

def verify_customer_identity(phone: str, nic: str) -> bool:
    """
    Checks the database to ensure the provided phone number is mapped to the provided NIC.
    """
    conn = get_db_connection()
    if not conn:
        return False
        
    cursor = conn.cursor(dictionary=True)
    try:
        # Join customers and connections to verify the mapping
        query = """
            SELECT c.nic 
            FROM connections con
            JOIN customers c ON con.nic = c.nic
            WHERE con.phone = %s AND c.nic = %s
        """
        cursor.execute(query, (phone, nic))
        result = cursor.fetchone()
        
        return result is not None
    except Exception as e:
        print(f"Error verifying identity: {e}")
        return False
    finally:
        cursor.close()
        conn.close()
