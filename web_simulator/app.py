import sys
import os

# Ensure the root directory is in the system path so imports work correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Setup Mock LLM if enabled (Must be done before importing agents)
from core.mock_llm import setup_mock_if_enabled
setup_mock_if_enabled()

from flask import Flask, render_template, request, jsonify, session
import uuid
from agents.orchestrator import execute_agent_turn
from core.database import get_db_connection

app = Flask(__name__)
app.secret_key = "super_secret_telecom_key"  # Needed for flask sessions

@app.route('/')
def index():
    if 'session_id' not in session:
        session['session_id'] = "user_" + str(uuid.uuid4())[:8]
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    if 'session_id' not in session:
        session['session_id'] = "user_" + str(uuid.uuid4())[:8]
        
    data = request.json
    user_text = data.get("message", "")
    session_id = session['session_id']
    
    if not user_text:
        return jsonify({"response": "Please enter a message."})
        
    response_text = execute_agent_turn(user_text, session_id)
    return jsonify({"response": response_text})

@app.route('/api/terminate', methods=['POST'])
def terminate():
    session_id = session.get('session_id')
    if session_id:
        from core.session import session_store
        session_store.clear_session(session_id)
        # Also clear flask session
        session.clear()
    return jsonify({"success": True})

@app.route('/topup')
def topup():
    return render_template('topup.html')

@app.route('/api/topup', methods=['POST'])
def api_topup():
    data = request.json
    phone = data.get("phone")
    nic = data.get("nic")
    amount_str = data.get("amount")
    
    if not phone or not nic or not amount_str:
        return jsonify({"success": False, "message": "All fields are required."})
        
    try:
        amount = float(amount_str)
        if amount <= 0:
            return jsonify({"success": False, "message": "Amount must be greater than zero."})
            
        conn = get_db_connection()
        if not conn:
            return jsonify({"success": False, "message": "Database error."})
            
        cursor = conn.cursor(dictionary=True)
        
        # Verify identity
        cursor.execute("SELECT nic, wallet_balance FROM connections WHERE phone = %s", (phone,))
        result = cursor.fetchone()
        
        if not result or str(result['nic']).strip().lower() != str(nic).strip().lower():
            return jsonify({"success": False, "message": "Invalid Phone Number or NIC."})
            
        # Update wallet balance
        current_balance = float(result['wallet_balance'])
        new_balance = current_balance + amount
        
        cursor.execute("UPDATE connections SET wallet_balance = %s WHERE phone = %s", (new_balance, phone))
        
        # Insert transaction
        import datetime
        txn_id = "TOPUP-" + str(uuid.uuid4())[:8].upper()
        desc = f"Wallet reload of Rs. {amount:.2f}"
        
        cursor.execute("""
            INSERT INTO transaction_history (txn_id, phone, amount, type, description)
            VALUES (%s, %s, %s, %s, %s)
        """, (txn_id, phone, amount, 'RELOAD', desc))
        
        conn.commit()
        return jsonify({"success": True, "message": f"Successfully reloaded Rs. {amount:.2f}. New balance is Rs. {new_balance:.2f}."})
        
    except ValueError:
        return jsonify({"success": False, "message": "Invalid amount format."})
    except Exception as e:
        if 'conn' in locals() and conn:
            conn.rollback()
        return jsonify({"success": False, "message": f"An error occurred: {e}"})
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

if __name__ == '__main__':
    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
