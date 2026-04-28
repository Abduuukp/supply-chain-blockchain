# Supply Chain Blockchain — PRJN26-090

**Supply Chain Blockchain Simulation**
BCA Final Year Project | 45 Lab Hours

---

## Objective

Design and implement a Python-based blockchain simulation that demonstrates how an
immutable, cryptographically linked ledger can be used to secure supply chain data.
The project proves that any tampering with historical records is immediately and
unambiguously detectable — without requiring a central authority or database.

---

## How Blockchain Ensures Supply Chain Data Integrity

Traditional supply chain databases store data in mutable tables.  A rogue
employee, hacker, or even a software bug can silently alter a quantity figure,
swap an origin location, or delete a quality-check record with no trace left behind.

This project solves that problem using three blockchain properties:

| Property | What it means in this project |
|---|---|
| **Cryptographic linking** | Each block stores the SHA256 hash of the *previous* block. Change any byte of any old block and every subsequent hash becomes invalid. |
| **Immutability** | Once a block is appended, its content is "locked" by the hash it embeds into the next block. There is no legitimate `update` operation. |
| **Transparency** | Any participant can independently re-compute all hashes and verify that the chain is intact — no trust in a central server is required. |

### Step-by-step example

```
Block 1 (manufactured) ──hash──▶ Block 2 (quality_checked) ──hash──▶ Block 3 (shipped)
      ↑
   attacker changes quantity here
```

After tampering, Block 1's hash changes.  Block 2's `previous_hash` field no longer
matches Block 1's new hash.  The `validate_chain()` call immediately reports Block 2
as the first invalid block, exposing the attack.

---

## Project Structure

```
supply_chain_blockchain/
├── index.html           ← Web application entry point
├── styles.css           ← Website styling and responsive layout
├── app.js               ← Browser-based blockchain simulation logic
├── app.py               ← Flask server entry point for the website
├── blockchain.py        ← Block and Blockchain classes (SHA256 logic)
├── supply_chain.py      ← SupplyChainEntry model + 8-stage simulation
├── main.py              ← CLI menu and application entry point
├── utils.py             ← Pretty-printing, colour output, logging helpers
├── chain_log.txt        ← Auto-generated log file (created at runtime)
├── requirements.txt     ← Python dependencies
└── README.md            ← This file
```

---

## Technology Stack

| Tool | Purpose |
|---|---|
| HTML / CSS / JavaScript | Interactive website interface |
| Web Crypto API | SHA-256 hashing inside the browser |
| Local Storage | Preserves the current demo session in the browser |
| Flask | Local web server for the website version |
| Python 3.10+ | Original CLI implementation |
| `hashlib` (stdlib) | SHA256 block hashing |
| `datetime` (stdlib) | Block timestamps |
| `json` (stdlib) | Deterministic block serialisation |
| `logging` (stdlib) | File-based audit logging |
| `colorama` (pip) | Terminal colour output |

No external blockchain libraries. No databases. No frameworks.

---

## Setup & Installation

### Website Version

```bash
# 1 — Navigate to the project folder
cd supply_chain_blockchain

# 2 — (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3 — Install dependencies
pip install -r requirements.txt

# 4 — Run the Flask app
python app.py
```

Then open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

### CLI Version

#### Prerequisites

- Python 3.10 or newer
- pip

#### Steps

```bash
# 1 — Navigate to the project folder
cd supply_chain_blockchain

# 2 — (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3 — Install the only dependency
pip install -r requirements.txt

# 4 — Run the application
python main.py
```

> **Colorama is optional.** If you skip `pip install -r requirements.txt`,
> the app still runs in plain black-and-white text.

---

## Usage Guide

### Website

When you open the Flask app in your browser, the blockchain is automatically seeded with a realistic
8-stage product journey and presented through an interactive dashboard.

- `Validate Chain` checks every block hash and previous-hash link.
- `Run Tamper Demo` intentionally corrupts a historical block to show chain breakage.
- `Add Supply Chain Entry` appends a new block through the form.
- `Block Explorer` displays full details for the selected block.
- `Session Log` shows what happened during the browser session.

### CLI

When you start `main.py` the blockchain is automatically seeded with a realistic
8-stage product journey.  You are then presented with the main menu:

```
========================================================================
  SUPPLY CHAIN BLOCKCHAIN  —  PRJN26-090
  Secure Decentralized Data Storage for Supply Chain Integrity
========================================================================

  (a) View entire blockchain
  (b) Add new supply chain entry
  (c) Validate chain integrity
  (d) Tamper with a block  [DEMO — shows chain breakage]
  (e) View specific block details
  (f) Exit

========================================================================
```

### Option (a) — View entire blockchain

Lists all blocks with a one-line summary (index, status, product, truncated hash)
and marks each block as `[VALID]` or `[INVALID]`.

### Option (b) — Add new supply chain entry

Prompts you to fill in product name, origin, destination, quantity, status, handler,
and optional notes.  A new block is appended and logged.

### Option (c) — Validate chain integrity

Runs through every block, re-computes each hash, and checks that every
`previous_hash` link is intact.  Prints a clear VALID / INVALID banner.

### Option (d) — Tamper demo

Lets you choose any block index and overwrite its quantity/notes **without**
recalculating the hash.  The chain is immediately re-validated so you can see
exactly which block (and all subsequent ones) become invalid.

### Option (e) — View specific block details

Shows the full detail view of a single block: all data fields, the full
`previous_hash`, and the full `block hash`.

### Option (f) — Exit

Gracefully closes the application.  All session activity is saved to `chain_log.txt`.

---

## Sample Output

### Blockchain listing (option a)

```
========================================================================
  SUPPLY CHAIN BLOCKCHAIN  —  9 blocks
========================================================================
  Block #  0  | GENESIS                  | GENESIS              | hash: 3f4a2b1c9d8e7f6a...  [VALID]
  Block #  1  | RAW_MATERIAL_SOURCED      | SmartPhone X200      | hash: a1b2c3d4e5f67890...  [VALID]
  Block #  2  | MANUFACTURED              | SmartPhone X200      | hash: 9f8e7d6c5b4a3210...  [VALID]
  ...
  Block #  8  | DELIVERED                 | SmartPhone X200      | hash: ff00112233445566...  [VALID]
========================================================================

  Chain integrity: VALID — all 9 blocks are intact.
```

### After tampering with block #2 (option d)

```
  Validation result               : INVALID / TAMPERED
  First corrupt block             : #2
  WARNING — Block #2 and all subsequent blocks are untrustworthy.
```

### Full block detail (option e)

```
========================================================================
  BLOCK #2
------------------------------------------------------------------------
  Timestamp      : 2026-04-04T10:23:45.123456

  Supply Chain Data
    Product      : SmartPhone X200
    Status       : MANUFACTURED
    Origin       : Assembly Line B3, Shenzhen Factory
    Destination  : QA Lab — Floor 5, Shenzhen Factory
    Quantity     : 1000 units
    Handler      : TechAssemble Corp.
    Notes        : PCB soldering, screen bonding, and chassis assembly completed.

  Cryptographic Links
    Prev Hash    : a1b2c3d4e5f678901234567890abcdef...
    Block Hash   : 9f8e7d6c5b4a321098765432fedcba01...
========================================================================
```

---

## Understanding the Immutable Ledger Concept

An **immutable ledger** is a record-keeping system where past entries cannot be
changed or deleted — only new entries can be appended.

In this simulation:

1. **Append-only** — `Blockchain.add_block()` only ever appends.
   There is no `update_block()` or `delete_block()` in legitimate code.

2. **Self-verifying** — `validate_chain()` re-derives every hash from scratch.
   No external database or trusted party is needed to confirm integrity.

3. **Tamper-evident** — `tamper_block()` exists only for the demo.  In the real
   world this operation would require rewriting every subsequent block's hash
   (a "51% attack" in distributed networks), which is computationally infeasible
   when the chain is replicated across many nodes.

4. **Audit trail** — Every action (block additions, validations, tamper attempts)
   is written to `chain_log.txt` with a timestamp, providing a human-readable
   audit log alongside the cryptographic one.

---

## Logging

All application events are appended to `chain_log.txt` in the project directory:

```
2026-04-04 10:23:45 | INFO     | Block #1 added | status=raw_material_sourced | hash=a1b2c3d4e5f67890...
2026-04-04 10:23:45 | INFO     | Block #2 added | status=manufactured | hash=9f8e7d6c5b4a3210...
...
2026-04-04 10:25:11 | INFO     | Validation result: VALID
2026-04-04 10:26:03 | INFO     | TAMPER applied to block #2 | new_qty=9999 | new_notes=Falsified record
2026-04-04 10:26:03 | INFO     | Validation result: INVALID (first bad block: #2)
```

---

## Author

Student project — BCA Final Year, PRJN26-090
```
```
