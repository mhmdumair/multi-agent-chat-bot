# 🛰️ Dialog Telecom Multi-Agent Customer Care AI System

An enterprise-grade customer care AI assistant built with **Google's Agent Development Kit (ADK)** and **Gemini 2.5 Flash**. The system implements an **Intent Routing with Dynamic State Machine Handoff** architecture, connecting directly to a local **MySQL** database cluster to manage account audits, package activations, automated subscription renewals, and emergency credit tracking.

---

## 🏗️ 1. Core Architecture (Multi-Agent Structure)

This system abandons the traditional, monolithic "single-chatbot" approach in favor of a **Multi-Agent Orchestration Blueprint**. By distributing responsibilities among isolated, specialized agents, the system achieves lower latency, greater factual accuracy, and hardened security boundaries.

### Architecture Overview
The system workflow, routing pipeline, and agent switching logic are visually mapped out in the architectural diagram:

![System Architecture](docs/architecture_diagram.png)

### 🧠 Intent Detection, Dynamic Switching, and Guardrails
1. **The Triage Router:** Every incoming message is first parsed by a central router running at a strict `temperature=0.0`. It maps the natural language text into a structured JSON payload containing an `intent` classification (`BILLING`, `PAYMENT`, or `GENERAL`).
2. **The Principle of Least Privilege:** 
   * **Billing Agent:** Connected via a read-only database user profile. It cannot execute transactions or modify accounting state flags. If a customer asks it to activate a plan, it politely declines and emits a handoff token.
   * **Payment Agent:** Granted write access to required fields. It holds a **Hard Security Guardrail Block**: if a connection profile has an unpaid credit loan flag, it automatically halts new package provisioning until the debt is cleared.
3. **Mid-System Session Handoff:** The runtime orchestrator actively monitors the response streams. When an agent appends a transition token (like `[ROUTE_TO_PAYMENT]`), the system tears down the active context and dynamically activates the target agent mid-session.

---

## 🗄️ 2. Database Schema & Field Architecture

The relational database layout maps directly to real-world telecom operational configurations. For a visual representation of tables, primary/foreign keys, and cardinalities, refer to the entity-relationship diagram:

![Entity Relationship Diagram](docs/ER-diagram.png)

### `customers`
*Manages core identity profiles.*
* `nic` (VARCHAR(15) | PRIMARY KEY): National Identity Card tracker. Accommodates legacy 9-digit alphanumeric and modern 12-digit numeric formats used in Sri Lanka.
* `name` (VARCHAR(100)): Full legal customer name used by agents for interface personalization.
* `email` (VARCHAR(100) | UNIQUE): User communication anchor for digital billing receipts.
* `status` (VARCHAR(20)): Master profile control switch (`ACTIVE`, `SUSPENDED`).

### `connections`
*Tracks real-time network allowance counters, live wallet balances, and credit debt locks.*
* `phone` (VARCHAR(15) | PRIMARY KEY): Unique mobile directory number identifier (e.g., `0777123456`).
* `nic` (VARCHAR(15) | FOREIGN KEY): Maps the line to a verified identity in the `customers` table.
* `type` (VARCHAR(10)): Classification constraint defining cellular account models (`PREPAID`, `POSTPAID`).
* `wallet_balance` (DECIMAL(10,2)): Live monetary credit stored on-device to power automated add-ons and manual renewals.
* `current_data_gb` (DECIMAL(10,2)): Remaining high-speed anytime internet quota capacity.
* `current_voice_mins` (INT): Voice minutes remaining. `-1` denotes an unlimited quota.
* `current_sms_count` (INT): Remaining text message allotment.
* `auto_renew_enabled` (BOOLEAN): Flag determining whether background loop crons should automatically renew plans on expiry.
* `loan_amount_due` (DECIMAL(10,2)): Outstanding emergency loan amount.
* `has_active_loan` (BOOLEAN): **The Functional Security Lock Flag.** When resolving to `TRUE`, it acts as an immediate application barrier, preventing any new package activations until the debt is paid.

### `packages`
*The static product catalog defining data, voice, and pricing configurations.*
* `pkg_id` (VARCHAR(50) | PRIMARY KEY): Unique system string identifier (e.g., `BLASTER_1249`).
* `category` (VARCHAR(50)): Plan classification groups (`ULTRA`, `BLASTER`, `PURE_DATA`, `POWER_PLAN`).
* `name` (VARCHAR(100)): Public consumer-facing package label (e.g., `Unlimited Blaster 1249`).
* `price` (DECIMAL(10,2)): Tax-inclusive upfront cost deducted from a user's wallet.
* `data_gb` (DECIMAL(10,2)): High-speed anytime data quota granted upon purchase.
* `voice_minutes` (VARCHAR(50)): Custom text capacity metrics (`UNLIMITED` or specific integer thresholds).
* `sms_count` (INT): Total short messages bundled into the plan.
* `validity_days` (INT): The active lifetime window of the plan (e.g., 7 or 30 days).

### `additional_services`
*The Value-Added Services (VAS) core configuration table.*
* `service_id` (VARCHAR(30) | PRIMARY KEY): Machine-readable lookup code for extra services (e.g., `VAS_NEWS_SMS`).
* `service_name` (VARCHAR(100)): Public label of the value-added bundle.
* `monthly_rental` (DECIMAL(10,2)): Recurring cost deducted from the user's wallet balance.
* `category` (VARCHAR(50)): Operational domains (`CONTENT`, `ENTERTAINMENT`, `UTILITY`).

### `subscriptions`
*Chronological historical archive logging all successful package activations.*
* `sub_id` (SERIAL | PRIMARY KEY): Unique incremental transaction identifier.
* `phone` (VARCHAR(15) | FOREIGN KEY): Maps the history instance back to the connection line.
* `pkg_id` (VARCHAR(50) | FOREIGN KEY): The package template profile provisioned.
* `activated_date` (DATE): Timestamp marking when the active billing loop started.
* `expiry_date` (DATE): Critical deadline date defining the plan's validity boundary.
* `activation_method` (VARCHAR(30)): Process audit classification (`MANUAL_RELOAD`, `WALLET_DEDUCTION`, `AUTO_RENEWAL`, `EMERGENCY_LOAN`).
* `status` (VARCHAR(20)): Current lifecycle state of the row item (`ACTIVE`, `EXPIRED`).

### `active_services`
*Live junction table mapping connections to their current active value-added services (VAS).*
* `mapping_id` (SERIAL | PRIMARY KEY): Auto-incrementing row primary key.
* `phone` (VARCHAR(15) | FOREIGN KEY): Target connection line number receiving the feature.
* `service_id` (VARCHAR(30) | FOREIGN KEY): Mapped value-added service reference code.
* `subscribed_date` (DATE): Precise calendar day the add-on feature was enabled.

### `auto_renew_logs`
*Audit journal logging background system failures.*
* `log_id` (SERIAL | PRIMARY KEY): Auto-incrementing error tracker primary key.
* `phone` (VARCHAR(15) | FOREIGN KEY): Target connection experiencing background friction.
* `attempted_pkg_id` (VARCHAR(50) | FOREIGN KEY): Package template code that failed to deploy.
* `attempted_at` (TIMESTAMP): Execution window when the background task failed.
* `failure_reason` (TEXT): Full text log detailing why the loop failed (e.g., `INSUFFICIENT_WALLET_BALANCE`).

### `transaction_history`
*The ledger tracking cash movements.*
* `txn_id` (VARCHAR(50) | PRIMARY KEY): Unique receipt token.
* `phone` (VARCHAR(15) | FOREIGN KEY): Connection profile linked to the transaction.
* `amount` (DECIMAL(10,2)): Absolute value processed.
* `type` (VARCHAR(30)): Operation classification (`RELOAD_TOPUP`, `PACKAGE_PURCHASE`, `VAS_DEDUCTION`, `LOAN_ADVANCE`, `LOAN_SETTLEMENT`).
* `description` (TEXT): Human-readable audit log detailing why the funds were moved.
* `processed_at` (TIMESTAMP): Execution completion timestamp.

---

## 📂 3. Folder Structure & File Manifest

The codebase uses a modular structure to enforce clear separation of concerns.

```text
Multi-agent-chat-bot/
│
├── .env                        # 🔒 Stores your Gemini API keys and database credentials (hidden)
├── requirements.txt            # 📦 List of third-party Python dependencies
│
├── docs/                       # 📂 Architecture media assets and DB backup files
│   ├── architecture_diagram.png
│   ├── ER-diagram.png
│   ├── table_customers_v2.csv
│   └── ...
│
├── core/                       # ⚙️ System settings and prompts
│   ├── __init__.py
│   └── prompts.py              # System instructions and state-switching tokens for agents
│
├── tools/                      # 🛠️ Python functions bound to your AI models
│   ├── __init__.py
│   ├── billing_tools.py        # Read-Only functions (SELECT queries for billing data)
│   └── payment_tools.py        # Transactional functions (UPDATE/INSERT queries for payments)
│
└── agents/                     # 🤖 AI model definitions and orchestrator
    ├── __init__.py
    ├── router_agent.py         # Zero-temperature intent classifier
    └── orchestrator.py         # Manages agent loops and session handoffs
```

### File Responsibilities

* **`core/prompts.py`**: Centralizes long system instructions. Storing them here keeps agent code clean and easy to read.
* **`tools/billing_tools.py`**: Contains functions to securely query cellular metrics. Uses read-only database connections.
* **`tools/payment_tools.py`**: Houses transactional business functions. Enforces debt rules and handles updates and inserts.
* **`agents/router_agent.py`**: Uses Gemini structured outputs to quickly classify user queries into intents.
* **`agents/orchestrator.py`**: The system kernel. Binds the appropriate tools to the active agent, manages the conversational state, and triggers handoffs based on target tokens.

---

## 🛠️ 4. Tools Breakdown by Agent

The system uses tools to bridge natural language prompts with your live local MySQL database.

### 🤖 Billing Specialist Agent Tools (Read-Only)

* **`get_customer_profile(phone)`**: Reads basic account identity metadata fields from customers.
* **`check_balances_and_loans(phone)`**: Checks active network quotas, wallet levels, and outstanding emergency loan debt via connections.
* **`view_subscription_history(phone)`**: Pulls historical records from subscriptions to review past package purchases.
* **`view_auto_renew_failures(phone)`**: Inspects `auto_renew_logs` to explain exactly why a plan failed to renew automatically.

### 🔒 Secure Payment Agent Tools (Write & Update)

* **`top_up_wallet(phone, amount, payment_source)`**: Credits money to a customer's `wallet_balance` and records a ledger transaction inside `transaction_history`.
* **`pay_off_loan(phone, payment_source)`**: Settles active emergency credit lines, resets debt to `0.00`, sets `has_active_loan` to `FALSE`, and logs a settlement transaction.
* **`activate_package(phone, pkg_id)`**: Checks for debt locks first. If `has_active_loan` is true, it halts the operation and requests a loan settlement. If false, it verifies wallet funds, updates balances, adds new network quotas, and registers a row inside `subscriptions`.