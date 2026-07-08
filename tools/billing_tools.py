import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import get_db_connection
from core.logger import get_logger

logger = get_logger("billing_tools")

def verify_customer_identity(phone: str, nic: str) -> bool:
    """Checks the database to ensure the provided phone number is mapped to the provided NIC."""
    conn = get_db_connection()
    if not conn:
        return False
        
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT c.nic 
            FROM connections con
            JOIN customers c ON con.nic = c.nic
            WHERE con.phone = %s AND c.nic = %s
        """
        logger.debug(f"[BILLING_TOOLS] [SQL_QUERY] {query.strip()} | params: ({phone}, {nic})")
        cursor.execute(query, (phone, nic))
        result = cursor.fetchone()
        return result is not None
    except Exception as e:
        print(f"Error verifying identity: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def get_customer_profile(phone: str) -> str:
    """Fetches the identity profile mapped to the phone number."""
    conn = get_db_connection()
    if not conn:
        return "System Error: Cannot connect to database."
        
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT c.name, c.email, c.status 
            FROM customers c 
            JOIN connections con ON c.nic = con.nic 
            WHERE con.phone = %s
        """
        cursor.execute(query, (phone,))
        result = cursor.fetchone()
        if result:
            return f"Name: {result['name']}, Email: {result['email']}, Status: {result['status']}"
        return "Customer profile not found."
    except Exception as e:
        return f"Error fetching profile: {str(e)}"
    finally:
        cursor.close()
        conn.close()

def check_balances_and_loans(phone: str) -> str:
    """Checks the user's wallet, data quotas, and any emergency credit debt."""
    conn = get_db_connection()
    if not conn:
        return "System Error: Cannot connect to database."
        
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT type, wallet_balance, current_data_gb, current_voice_mins, 
                   loan_amount_due, has_active_loan 
            FROM connections 
            WHERE phone = %s
        """
        logger.debug(f"[BILLING_TOOLS] [SQL_QUERY] {query.strip()} | params: ({phone},)")
        cursor.execute(query, (phone,))
        result = cursor.fetchone()
        logger.debug(f"[BILLING_TOOLS] [DB_READ] check_balances_and_loans returned {bool(result)}")
        if result:
            status = f"Account Type: {result['type']}\n"
            status += f"Wallet Balance: Rs. {result['wallet_balance']}\n"
            status += f"Data Remaining: {result['current_data_gb']} GB\n"
            status += f"Voice Remaining: {result['current_voice_mins']} mins\n"
            
            if result['has_active_loan']:
                status += f"⚠️ ACTIVE LOAN: Rs. {result['loan_amount_due']} due. You must settle this before buying new packages."
            else:
                status += "No active loans."
            return status
        return "Connection details not found."
    except Exception as e:
        return f"Error fetching balances: {str(e)}"
    finally:
        cursor.close()
        conn.close()

def view_subscription_history(phone: str) -> str:
    """Pulls the history of activated packages."""
    conn = get_db_connection()
    if not conn:
        return "System Error: Cannot connect to database."
        
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT p.name, s.activated_date, s.expiry_date, s.status 
            FROM subscriptions s 
            JOIN packages p ON s.pkg_id = p.pkg_id 
            WHERE s.phone = %s 
            ORDER BY s.activated_date DESC LIMIT 5
        """
        cursor.execute(query, (phone,))
        results = cursor.fetchall()
        
        if not results:
            return "No previous subscription history found."
            
        history = "Recent Subscriptions:\n"
        for r in results:
            history += f"- {r['name']} (Status: {r['status']}) | Activated: {r['activated_date']} | Expires: {r['expiry_date']}\n"
        return history
    except Exception as e:
        return f"Error fetching subscriptions: {str(e)}"
    finally:
        cursor.close()
        conn.close()

def view_auto_renew_failures(phone: str) -> str:
    """Checks why a plan failed to auto-renew."""
    conn = get_db_connection()
    if not conn:
        return "System Error: Cannot connect to database."
        
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT attempted_pkg_id, attempted_at, failure_reason 
            FROM auto_renew_logs 
            WHERE phone = %s 
            ORDER BY attempted_at DESC LIMIT 3
        """
        cursor.execute(query, (phone,))
        results = cursor.fetchall()
        
        if not results:
            return "No recent auto-renew failures."
            
        failures = "Recent Auto-Renew Failures:\n"
        for r in results:
            failures += f"- Package {r['attempted_pkg_id']} failed on {r['attempted_at']}. Reason: {r['failure_reason']}\n"
        return failures
    except Exception as e:
        return f"Error fetching auto-renew failures: {str(e)}"
    finally:
        cursor.close()
        conn.close()

def view_transaction_history(phone: str) -> str:
    """Pulls the history of top-ups and payments."""
    conn = get_db_connection()
    if not conn:
        return "System Error: Cannot connect to database."
        
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT txn_id, amount, type, description, processed_at 
            FROM transaction_history 
            WHERE phone = %s 
            ORDER BY processed_at DESC LIMIT 5
        """
        logger.debug(f"[BILLING_TOOLS] [SQL_QUERY] {query.strip()} | params: ({phone},)")
        cursor.execute(query, (phone,))
        results = cursor.fetchall()
        logger.debug(f"[BILLING_TOOLS] [DB_READ] view_transaction_history returned {len(results)} rows")
        
        if not results:
            return "No previous transaction history found."
            
        history = "Recent Transactions:\n"
        for r in results:
            history += f"- [{r['processed_at']}] {r['type']}: Rs. {r['amount']} ({r['description']})\n"
        return history
    except Exception as e:
        return f"Error fetching transactions: {str(e)}"
    finally:
        cursor.close()
        conn.close()

def view_active_vas(phone: str) -> str:
    """Fetches the user's active Value Added Services (VAS) and their monthly charges."""
    conn = get_db_connection()
    if not conn:
        return "System Error: Cannot connect to database."
        
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT a.service_id, s.service_name, s.monthly_rental, a.subscribed_date 
            FROM active_services a
            JOIN additional_services s ON a.service_id = s.service_id
            WHERE a.phone = %s 
        """
        cursor.execute(query, (phone,))
        results = cursor.fetchall()
        
        if not results:
            return "No active Value Added Services (VAS) on this account."
            
        vas_list = "Active Value Added Services (VAS):\n"
        for r in results:
            vas_list += f"- {r['service_name']} | Charged Rs. {r['monthly_rental']}/month | Subscribed on: {r['subscribed_date']}\n"
        return vas_list
    except Exception as e:
        return f"Error fetching active VAS: {str(e)}"
    finally:
        cursor.close()
        conn.close()
