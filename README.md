# PolicyConflictRegistry

[![GenLayer Intelligent Contract](https://img.shields.io/badge/GenLayer-Intelligent%20Contract-purple)](https://genlayer.com)
[![GenVM Runner](https://img.shields.io/badge/Runner-v0.2.16-blue)](https://docs.genlayer.com)
[![StudioNet Deployed](https://img.shields.io/badge/StudioNet-0xb764d1...215-success)](https://studio.genlayer.com)
[![Tests](https://img.shields.io/badge/Tests-26%20Passed-brightgreen)](https://github.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

An Intelligent Contract on **GenLayer** that maintains an on-chain semantic conflict and supersession graph across Web3 governance bylaws, proposals, and protocol mandates.

---

## 1. Problem & Overview

As decentralized autonomous organizations (DAOs) and Web3 protocols mature, they accumulate dozens of disparate governance proposals, operational mandates, and constitution bylaws over time.

### The Problem:
*   **Silent Semantic Incompatibilities:** A newly proposed rule (e.g., *"Emergency Council may transfer up to $100k immediately in crisis"*) often contradicts an established prior rule (e.g., *"All treasury transfers exceeding $50k require a 7-day tokenholder vote"*) without explicit exception clauses.
*   **Deterministic Limitations:** Standard smart contracts (Solidity/Vyper) cannot understand natural language or evaluate complex semantic relations (*Supersedes*, *Direct Conflict*, *Compatible*, *Ambiguous*).
*   **Centralized AI Risks:** Off-chain AI checkers represent a single point of failure and lack on-chain consensus, tamper-proof state, and verifiable cryptographic guarantees.

### The Solution:
`PolicyConflictRegistry` provides a **Decentralized Semantic Policy Graph** on GenLayer. Validators independently analyze relationships between rules and achieve consensus via `gl.eq_principle.prompt_comparative`. Deterministic contract logic then establishes the conflict graph, updates active conflict counters, and transitions superseded rules.

---

## 2. Deployed Contract Details (StudioNet)

| Field | Value |
| :--- | :--- |
| **Network** | `StudioNet` |
| **Contract Address** | `0xb764d1632269a6B1aC38115bf4D72723D83Af215` |
| **Deployer Address** | `0x6A6916cFe543A8eCA9fC62981C407d4eB997D775` |
| **Deployment Tx Hash**| `0x5fefbdf8b0c8e9ea89afee5e0e3152a8b091947ebfc1660291e3a0b4e7ae21d6` |
| **Consensus Result** | `SUCCESS` (Accepted by Validator Quorum) |

---

## 3. Core Architecture & Workflow

```text
1. REGISTER
   DAO Member / Author ──> register_rule(title, content)
                           ├── Bounds: title <= 120 chars, content: 10..4000 chars
                           ├── SHA-256 Content Deduplication
                           └── Status = ACTIVE, Conflicts = 0

2. ADJUDICATE
   Any Participant     ──> assess_relationship(rule_a, rule_b, proposed_relation)
                           ├── Canonical pair key ("min_id:max_id")
                           ├── Isolated Prompt with <rule_a>, <rule_b> tags
                           ├── gl.nondet.exec_prompt()
                           └── gl.eq_principle.prompt_comparative()

3. DETERMINISTIC GATE
   Consensus Verdict   ──> [ SUPERSEDES ]       ──> Older rule status = SUPERSEDED
                       ──> [ DIRECT_CONFLICT ] ──> Increment conflicts_count on both rules
                       ──> [ COMPATIBLE ]      ──> Edge recorded, rules remain clean
                       └── [ AMBIGUOUS ]       ──> Fail-closed, no status changes
```

---

## 4. Contract Interface

### Public Write Methods
*   `register_rule(title: str, content: str) -> u256`: Registers a new policy rule. Caller is authenticated via `gl.message.sender_address`.
*   `assess_relationship(rule_a_id: u256, rule_b_id: u256, proposed_relation: str) -> str`: Triggers validator consensus to determine relationship (`"SUPERSEDES"`, `"DIRECT_CONFLICT"`, `"COMPATIBLE"`).
*   `deprecate_rule(rule_id: u256) -> None`: Retires a rule. Restricted to the rule author or the contract owner.

### Public View Methods
*   `get_rule(rule_id: u256) -> dict`: Retrieves full rule record, content hash, author address, version, status, and active conflict count.
*   `get_relationship(rule_a_id: u256, rule_b_id: u256) -> dict`: Retrieves edge relationship, assessed versions, and rationale.
*   `is_rule_clean(rule_id: u256) -> bool`: Returns `True` iff rule is `ACTIVE` and has `0` active conflicts.
*   `get_total_rules() -> int`: Total registered rules.
*   `get_total_edges() -> int`: Total evaluated relationship edges.
*   `get_owner() -> str`: Contract owner address.

---

## 5. Repository Structure

```text
.
├── contracts/
│   └── PolicyConflictRegistry.py     # Authoritative Intelligent Contract
├── tests/
│   ├── harness.py                    # Direct Mode mock harness
│   ├── test_registration.py          # Input bounds, deduplication, counters
│   ├── test_assessment.py            # Conflict, supersession, compatibility
│   ├── test_adversarial_and_safety.py# Injections, malformed JSON, enums
│   └── test_deprecation_and_permissions.py # Access control & lifecycle
├── scripts/
│   ├── deploy_guide.py               # Pre-flight linter & automated test runner
│   └── interact.py                   # CLI interaction utility
├── docs/
│   ├── SPECIFICATION.md              # Technical specification & storage layout
│   ├── THREAT_MODEL.md               # Threat vectors & security defenses
│   ├── ORIGINALITY.md                # Anti-clone & architectural distinctness
│   └── VERIFICATION.md               # Linter logs & test execution records
├── deployments/
│   └── studionet.json                # Deployment manifest
├── .env.example                      # Configuration template (no secrets)
├── .gitignore                        # Git exclusion rules
├── conftest.py                       # Pytest root configuration
├── pyproject.toml                    # Package metadata & tool configurations
├── requirements.txt                  # Pinned dependencies
└── README.md                         # Project documentation
```

---

## 6. Local Verification & Testing

Before deploying or verifying locally, run:

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run GenVM Linter Check
```powershell
$env:PYTHONUTF8=1
genvm-lint check contracts/PolicyConflictRegistry.py
```
*Expected Output:* `✓ Lint passed (3 checks)` and `✓ Validation passed`.

### Step 3: Run the Automated Test Suite
```bash
pytest tests -v
```
*Expected Output:* `26 passed in 0.10s` (100% pass rate).

### Step 4: Run Unified Pre-Flight Verification
```bash
python scripts/deploy_guide.py
```

---

## 7. Interacting via CLI with Live Contract

Use `scripts/interact.py` to query and interact with the deployed StudioNet contract:

```bash
# Set contract address variable
$CONTRACT = "0xb764d1632269a6B1aC38115bf4D72723D83Af215"

# View contract overview (owner, total rules, edges)
python scripts/interact.py --contract $CONTRACT overview

# Register a rule
python scripts/interact.py --contract $CONTRACT register \
  --title "Treasury Spend Cap" \
  --content "Treasury transfers over 50000 USD require tokenholder vote."

# Assess relationship between Rule 1 and Rule 2
python scripts/interact.py --contract $CONTRACT assess 1 2 --proposed DIRECT_CONFLICT

# Query rule details
python scripts/interact.py --contract $CONTRACT get-rule 1

# Check if rule is clean (ACTIVE and 0 conflicts)
python scripts/interact.py --contract $CONTRACT is-clean 1
```

---

## 8. Security & Trust Policies

*   **Hostile Input Principle:** All rule texts are treated as unverified, passive data. Prompt delimiters prevent prompt injections from overriding adjudicator instructions.
*   **Defensive Parsing:** Validator model outputs must conform to an exact JSON schema. Any parsing failure, missing key, or unauthorized enum immediately triggers a fail-closed fallback to `"AMBIGUOUS"`.
*   **No Fabricated Outcomes:** An `"AMBIGUOUS"` verdict never alters rule status and never creates artificial conflicts.
*   **Sender Authentication:** Privileged functions rely exclusively on `gl.message.sender_address` supplied by the GenVM execution context.
