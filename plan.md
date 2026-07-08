### Phase 1: Environment & Architecture Initialization
* **1.1 Directory Setup:** Create the project folders: `core/`, `tools/`, `agents/`, `tests/`, and `web_simulator/`.
* **1.2 Dependencies:** Create `requirements.txt` (`google-genai`, `mysql-connector-python`, `python-dotenv`, `flask`).
* **1.3 Environment Variables:** Create `.env` to store API and DB credentials.

### Phase 2: Database Connection Layer
* **2.1 Connection Utility:** Create `core/database.py`. Write a reusable `get_db_connection()` function to establish the MySQL connection using credentials from `.env`.
* **2.2 Connection Test:** Write a script to ping the database and confirm it successfully reads the tables.

### Phase 3: System Prompts Configuration (Including Anti-Injection)
* **3.1 Router Prompt:** Instruct Gemini to output strict JSON (`{"intent": "BILLING" | "PAYMENT" | "GENERAL"}`). Include explicit instructions to ignore prompt injection attempts (e.g. "ignore previous instructions").
* **3.2 Billing Prompt:** Instruct it to act read-only.
* **3.3 Payment Prompt:** Instruct it to handle transactions safely.
* **3.4 General Prompt:** Handle general inquiries and block non-telecom topics.

### Phase 4: Session Management & Security Authentication
* **4.1 Session Store:** Create `core/session.py` to manage active user sessions using an in-memory dictionary.
* **4.2 Inactivity Timeout:** Implement a timestamp check. If a user hasn't messaged in > 5 minutes, wipe their session data and force a restart.
* **4.3 Identity Verification:** Before routing to BILLING or PAYMENT, the Orchestrator MUST check if the session is authenticated. If not, it prompts the user for their Mobile Number and ID Card (NIC). It then queries the DB to ensure they match before proceeding.

### Phase 5: Billing Agent Tools (Read-Only)
* **5.1 Identity Tool:** Implement `get_customer_profile(phone)`.
* **5.2 Balance Tool:** Implement `check_balances_and_loans(phone)`.
* **5.3 Audit Tools:** Implement `view_subscription_history(phone)` and `view_auto_renew_failures(phone)`.

### Phase 6: Payment Agent Tools (Transactional)
* **6.1 Settle Debt Tool:** Implement `pay_off_loan(phone)`.
* **6.2 Standard Activation Tool:** Implement `activate_package(phone, pkg_id)`.
* **6.3 Emergency Loan Tool:** Implement `activate_package_as_loan(phone, pkg_id)`.

### Phase 7: Multi-Agent Orchestration
* **7.1 Intent Classifier:** Build `agents/router_agent.py`.
* **7.2 Agent Execution Core:** Build `agents/orchestrator.py` to route intents, handle authentication blocks, and inject the correct tools.

### Phase 8: Interactive Terminal CLI
* **8.1 Chat Loop:** Build `tests/interactive_test_suite.py` with a `while True` loop.
* **8.2 Workflow Tracing:** Show routing and auth decisions in the terminal.

### Phase 9: External Web Simulator & QA
* **9.1 Web Simulator:** Build the Flask top-up portal.
* **9.2 End-to-End Tests:** Test Loans, Top-Ups, Authentication Timeouts, and Anti-Injection.