### Phase 1: Environment & Architecture Initialization
* **1.1 Directory Setup:** Create the project folders: `core/`, `tools/`, `agents/`, `tests/`, and `web_simulator/`.
* **1.2 Dependencies:** Create `requirements.txt` (`google-genai`, `mysql-connector-python`, `python-dotenv`, `flask` for the web simulator). Install them in your virtual environment.
* **1.3 Environment Variables:** Create `.env` to store `GEMINI_API_KEY`, `DB_HOST`, `DB_USER`, `DB_PASS`, and `DB_NAME`.

### Phase 2: Database Connection Layer
* **2.1 Connection Utility:** Create `core/database.py`. Write a reusable `get_db_connection()` function to establish the MySQL connection using credentials from `.env`.
* **2.2 Connection Test:** Write a quick script to ping the database and confirm it successfully reads the tables you just loaded.

### Phase 3: System Prompts Configuration
* **3.1 Router Prompt:** In `core/prompts.py`, write `ROUTER_PROMPT` instructing Gemini to output strict JSON (`{"intent": "BILLING" | "PAYMENT" | "GENERAL"}`).
* **3.2 Billing Prompt:** Write `BILLING_PROMPT`. Instruct it to act read-only and use `[ROUTE_TO_PAYMENT]` if the user asks to buy something.
* **3.3 Payment Prompt:** Write `PAYMENT_PROMPT`. Instruct it to offer the external web simulator link if a transaction fails, and explain how to use the loan feature if the user explicitly asks.

### Phase 4: Billing Agent Tools (Read-Only)
* **4.1 Identity Tool:** Create `tools/billing_tools.py`. Implement `get_customer_profile(phone)` (queries `customers` table).
* **4.2 Balance Tool:** Implement `check_balances_and_loans(phone)` (queries `connections` table for data, voice, wallet, and loan status).
* **4.3 Audit Tools:** Implement `view_subscription_history(phone)` and `view_auto_renew_failures(phone)` (queries `subscriptions` and `auto_renew_logs`).
* **4.4 Unit Testing:** Run a standalone python script to test each tool and verify it returns formatted strings.

### Phase 5: Payment Agent Tools (Transactional)
* **5.1 Settle Debt Tool:** Create `tools/payment_tools.py`. Implement `pay_off_loan(phone)`. It must deduct from `wallet_balance`, set `loan_amount_due = 0`, and update `has_active_loan = FALSE`.
* **5.2 Standard Activation Tool:** Implement `activate_package(phone, pkg_id)`.
    * Check `has_active_loan`. If true, strictly block and return an error.
    * Check `wallet_balance`. If insufficient, return a failure message instructing the agent to provide the top-up link.
    * If valid, deduct balance and insert an `ACTIVE` row into `subscriptions`.
* **5.3 Emergency Loan Tool:** Implement `activate_package_as_loan(phone, pkg_id)`.
    * Check `has_active_loan`. If true, block.
    * If false, activate package, set `loan_amount_due` to package price, and set `has_active_loan = TRUE`.

### Phase 6: Multi-Agent Orchestration
* **6.1 Intent Classifier:** Create `agents/router_agent.py`. Initialize the Gemini client and write `route_intent(user_text)` using `temperature=0.0`.
* **6.2 Agent Execution Core:** Create `agents/orchestrator.py`. Write `execute_agent_turn(agent_type, user_text)` to dynamically inject the correct tools array (Billing vs. Payment).
* **6.3 State Machine Handoff:** Inside the orchestrator, add the string-matching logic to detect `[ROUTE_TO_PAYMENT]` and switch the agent state dynamically.

### Phase 7: Interactive Terminal CLI
* **7.1 Chat Loop:** Create `tests/interactive_test_suite.py`. Implement a `while True` loop to capture user input.
* **7.2 Workflow Tracing:** Add console print statements that visually show the router's decision and the active tool executions so interviewers can see the internal brain working.
* **7.3 Context Management:** Pass conversation history back and forth so the AI remembers the context of the chat session.

### Phase 8: External Web Simulator (Top-Up Portal)
* **8.1 Simulator Backend:** Create `web_simulator/app.py` (using a lightweight framework like Flask).
* **8.2 Top-Up UI:** Create a simple HTML page with an input for `Phone Number` and `Amount`.
* **8.3 SQL Injection:** When the form is submitted, execute an `UPDATE connections SET wallet_balance = wallet_balance + amount` query directly to the database.

### Phase 9: End-to-End System QA
* **9.1 Test Loan Flow:** Ask the CLI to buy a package as a loan. Verify the DB locks the account. Ask to buy a second package. Verify the CLI rejects you.
* **9.2 Test Settle Flow:** Ask the CLI to settle the loan. Verify the DB unlocks the account.
* **9.3 Test Top-Up Flow:** Ask to buy an expensive package. Get the rejection and simulator link. Add money via the web simulator. Tell the CLI "I reloaded". Verify it completes the purchase.