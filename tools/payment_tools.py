from core.database import get_db_connection
import uuid
import datetime
from core.logger import get_logger

logger = get_logger("payment_tools")

def generate_txn_id():
    return "TXN-" + str(uuid.uuid4())[:8].upper()

def pay_off_loan(phone: str, amount_to_pay: float) -> str:
    """
    Deducts the specified amount from the user's wallet to pay off an active loan.
    """
    conn = get_db_connection()
    if not conn:
        return "Database connection error."
        
    try:
        cursor = conn.cursor(dictionary=True)
        # Fetch current connection details
        cursor.execute("SELECT wallet_balance, loan_amount_due, has_active_loan FROM connections WHERE phone = %s", (phone,))
        result = cursor.fetchone()
        
        if not result:
            return f"No connection found for phone number {phone}."
            
        wallet = float(result['wallet_balance'])
        loan_due = float(result['loan_amount_due'])
        has_loan = result['has_active_loan']
        
        if not has_loan or loan_due <= 0:
            return "You do not have an active loan to pay off."
            
        amount = float(amount_to_pay)
        
        if amount <= 0:
            return "Payment amount must be greater than zero."
            
        if wallet < amount:
            return f"Insufficient wallet balance. Your balance is Rs. {wallet:.2f}, but you are trying to pay Rs. {amount:.2f}."
            
        # If paying more than due, cap it at loan due
        if amount > loan_due:
            amount = loan_due
            
        new_wallet = wallet - amount
        new_loan = loan_due - amount
        new_has_loan = 1 if new_loan > 0 else 0
        
        # Update connection
        update_query = """
        UPDATE connections 
        SET wallet_balance = %s, loan_amount_due = %s, has_active_loan = %s 
        WHERE phone = %s
        """
        logger.debug(f"[PAYMENT_TOOLS] [DB_WRITE] {update_query.strip()} | params: ({new_wallet}, {new_loan}, {new_has_loan}, {phone})")
        cursor.execute(update_query, (new_wallet, new_loan, new_has_loan, phone))
        
        # Insert transaction record
        txn_id = generate_txn_id()
        insert_txn = """
        INSERT INTO transaction_history (txn_id, phone, amount, type, description)
        VALUES (%s, %s, %s, %s, %s)
        """
        desc = f"Loan repayment of Rs. {amount:.2f}"
        logger.debug(f"[PAYMENT_TOOLS] [DB_WRITE] {insert_txn.strip()} | params: ({txn_id}, {phone}, {amount}, 'LOAN_REPAYMENT', '{desc}')")
        cursor.execute(insert_txn, (txn_id, phone, amount, 'LOAN_REPAYMENT', desc))
        
        conn.commit()
        return f"Successfully paid Rs. {amount:.2f} towards your loan. Your remaining loan balance is Rs. {new_loan:.2f}. New wallet balance: Rs. {new_wallet:.2f}. Transaction ID: {txn_id}."
        
    except Exception as e:
        conn.rollback()
        return f"An error occurred while processing your payment: {str(e)}"
    finally:
        cursor.close()
        conn.close()


def activate_package(phone: str, pkg_id: str) -> str:
    """
    Activates a specific package for the user, deducting the price from their wallet.
    """
    conn = get_db_connection()
    if not conn:
        return "Database connection error."
        
    try:
        cursor = conn.cursor(dictionary=True)
        
        # 1. Fetch package details
        cursor.execute("SELECT * FROM packages WHERE pkg_id = %s", (pkg_id,))
        pkg = cursor.fetchone()
        
        if not pkg:
            return f"Package ID '{pkg_id}' not found. Please verify the correct package ID."
            
        price = float(pkg['price'])
        
        # 2. Fetch user wallet
        cursor.execute("SELECT wallet_balance, current_data_gb, current_voice_mins, current_sms_count FROM connections WHERE phone = %s", (phone,))
        user = cursor.fetchone()
        
        if not user:
            return f"No connection found for phone number {phone}."
            
        wallet = float(user['wallet_balance'])
        
        if wallet < price:
            return f"Insufficient wallet balance to activate {pkg['name']}. Price is Rs. {price:.2f}, but your balance is Rs. {wallet:.2f}."
            
        # 3. Calculate updates
        new_wallet = wallet - price
        new_data = float(user['current_data_gb'] or 0) + float(pkg['data_gb'])
        
        # Extract numeric voice mins if possible
        voice_str = str(pkg['voice_minutes']).lower()
        if 'unlimited' in voice_str:
            new_voice = 99999
        else:
            try:
                new_voice = int(user['current_voice_mins'] or 0) + int(pkg['voice_minutes'])
            except:
                new_voice = int(user['current_voice_mins'] or 0)
                
        new_sms = int(user['current_sms_count'] or 0) + int(pkg['sms_count'])
        
        # Update connections
        update_conn = """
        UPDATE connections 
        SET wallet_balance = %s, current_data_gb = %s, current_voice_mins = %s, current_sms_count = %s
        WHERE phone = %s
        """
        logger.debug(f"[PAYMENT_TOOLS] [DB_WRITE] {update_conn.strip()} | params: ({new_wallet}, {new_data}, {new_voice}, {new_sms}, {phone})")
        cursor.execute(update_conn, (new_wallet, new_data, new_voice, new_sms, phone))
        
        # Insert subscription
        today = datetime.date.today()
        expiry = today + datetime.timedelta(days=int(pkg['validity_days']))
        
        insert_sub = """
        INSERT INTO subscriptions (phone, pkg_id, activated_date, expiry_date, activation_method, status)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(insert_sub, (phone, pkg_id, today, expiry, 'AI_AGENT', 'ACTIVE'))
        
        # Insert transaction
        txn_id = generate_txn_id()
        insert_txn = """
        INSERT INTO transaction_history (txn_id, phone, amount, type, description)
        VALUES (%s, %s, %s, %s, %s)
        """
        desc = f"Activated {pkg['name']}"
        cursor.execute(insert_txn, (txn_id, phone, price, 'PACKAGE_ACTIVATION', desc))
        
        conn.commit()
        return f"Successfully activated {pkg['name']}. Rs. {price:.2f} deducted. Your new wallet balance is Rs. {new_wallet:.2f}. The package is valid until {expiry.strftime('%Y-%m-%d')}. Transaction ID: {txn_id}."
        
    except Exception as e:
        conn.rollback()
        return f"An error occurred while activating the package: {str(e)}"
    finally:
        cursor.close()
        conn.close()

def activate_package_on_loan(phone: str, pkg_id: str) -> str:
    """
    Activates a package on loan if the user has 0 debt.
    Adds the package price to their loan balance.
    """
    conn = get_db_connection()
    if not conn:
        return "Database connection error."
        
    try:
        cursor = conn.cursor(dictionary=True)
        
        # 1. Fetch package details
        cursor.execute("SELECT * FROM packages WHERE pkg_id = %s", (pkg_id,))
        pkg = cursor.fetchone()
        
        if not pkg:
            return f"Package ID '{pkg_id}' not found."
            
        price = float(pkg['price'])
        
        # 2. Fetch user details and loan status
        cursor.execute("SELECT wallet_balance, loan_amount_due, has_active_loan, current_data_gb, current_voice_mins, current_sms_count FROM connections WHERE phone = %s", (phone,))
        user = cursor.fetchone()
        
        if not user:
            return f"No connection found for phone number {phone}."
            
        has_loan = user['has_active_loan']
        loan_due = float(user['loan_amount_due'])
        
        if has_loan or loan_due > 0:
            return f"You are not eligible for a loan because you already have an outstanding loan of Rs. {loan_due:.2f}."
            
        # 3. Calculate updates
        new_loan = loan_due + price
        new_has_loan = 1
        new_data = float(user['current_data_gb'] or 0) + float(pkg['data_gb'])
        
        voice_str = str(pkg['voice_minutes']).lower()
        if 'unlimited' in voice_str:
            new_voice = 99999
        else:
            try:
                new_voice = int(user['current_voice_mins'] or 0) + int(pkg['voice_minutes'])
            except:
                new_voice = int(user['current_voice_mins'] or 0)
                
        new_sms = int(user['current_sms_count'] or 0) + int(pkg['sms_count'])
        
        # Update connections (Wallet balance is NOT deducted)
        update_conn = """
        UPDATE connections 
        SET loan_amount_due = %s, has_active_loan = %s, current_data_gb = %s, current_voice_mins = %s, current_sms_count = %s
        WHERE phone = %s
        """
        logger.debug(f"[PAYMENT_TOOLS] [DB_WRITE] {update_conn.strip()} | params: ({new_loan}, {new_has_loan}, {new_data}, {new_voice}, {new_sms}, {phone})")
        cursor.execute(update_conn, (new_loan, new_has_loan, new_data, new_voice, new_sms, phone))
        
        # Insert subscription
        today = datetime.date.today()
        expiry = today + datetime.timedelta(days=int(pkg['validity_days']))
        
        insert_sub = """
        INSERT INTO subscriptions (phone, pkg_id, activated_date, expiry_date, activation_method, status)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(insert_sub, (phone, pkg_id, today, expiry, 'AI_AGENT_LOAN', 'ACTIVE'))
        
        # Insert loan transaction
        txn_id = generate_txn_id()
        insert_txn = """
        INSERT INTO transaction_history (txn_id, phone, amount, type, description)
        VALUES (%s, %s, %s, %s, %s)
        """
        desc = f"Emergency Loan Advance: Provisioned {pkg['name']} on deferred payment credit terms."
        cursor.execute(insert_txn, (txn_id, phone, price, 'LOAN_ADVANCE', desc))
        
        conn.commit()
        return f"Successfully provisioned {pkg['name']} on an Emergency Loan! Your wallet balance was not deducted. Your new loan balance is Rs. {new_loan:.2f}. The package is valid until {expiry.strftime('%Y-%m-%d')}. Transaction ID: {txn_id}."
        
    except Exception as e:
        conn.rollback()
        return f"An error occurred while provisioning the loan: {str(e)}"
    finally:
        cursor.close()
        conn.close()
