# Technical Specification: PolicyConflictRegistry

## 1. Overview & Architecture

`PolicyConflictRegistry` is an Intelligent Contract running on GenLayer's GenVM. It establishes an on-chain semantic conflict graph across governance bylaws, protocol policies, and organizational mandates.

```
       [ Proposal / Policy Input ]
                   │
                   ▼
       [ register_rule() ]  ──> SHA-256 Hash Deduplication & State Registration
                   │
       [ assess_relationship() ]
                   │
                   ├──> Isolated Prompt Construction (<rule_a>, <rule_b>)
                   │
                   ├──> gl.nondet.exec_prompt()  (LLM Judgment)
                   │
                   ├──> gl.eq_principle.prompt_comparative()  (Consensus Boundary)
                   │
                   ▼
       [ Deterministic Execution Gate ]
                   ├── Check exact verdict enum
                   ├── Update Relationship Edge ("min_id:max_id")
                   ├── Transition Older Rule to SUPERSEDED (if verdict == SUPERSEDES)
                   └── Update Conflict Counters (if verdict == DIRECT_CONFLICT)
```

---

## 2. Public Methods & Permissions

| Method | Type | Access | Arguments | Returns | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | Constructor | Deployer | None | None | Initializes registry with deployer as `owner`, 0 rules, 0 edges, and bounds (title: 120, content: 4000). |
| `register_rule` | Write | Anyone | `title: str`, `content: str` | `u256` (new rule ID) | Registers a new rule, hashes content, checks deduplication, assigns `ACTIVE` status. |
| `assess_relationship` | Write | Anyone | `rule_a_id: u256`, `rule_b_id: u256`, `proposed_relation: str` | `str` (consequential verdict) | Evaluates semantic relation via LLM consensus; updates graph, supersessions, and conflict counters. |
| `deprecate_rule` | Write | Owner / Author | `rule_id: u256` | None | Deprecates an existing rule. Reverts if called by unauthorized account. |
| `get_rule` | View | Public | `rule_id: u256` | `dict` | Returns full rule details, status, content hash, author hex, version, and conflict counts. |
| `get_relationship` | View | Public | `rule_a_id: u256`, `rule_b_id: u256` | `dict` | Returns edge status, relation enum, assessed versions, assessor address, and rationale. |
| `is_rule_clean` | View | Public | `rule_id: u256` | `bool` | Returns `True` iff rule is `ACTIVE` and `conflicts_count == 0`. Useful for DAO gatekeeping. |
| `get_total_rules` | View | Public | None | `int` | Returns count of registered rules. |
| `get_total_edges` | View | Public | None | `int` | Returns count of assessed relationship edges. |
| `get_owner` | View | Public | None | `str` | Returns contract owner address in hex format. |

---

## 3. Storage Layout & Data Types

*   `owner: Address` — Administrator / governance deployer address.
*   `rule_count: u256` — 1-based sequential counter of registered rules.
*   `edge_count: u256` — 1-based sequential counter of relationship edges.
*   `max_title_length: u256` — Hard ceiling on title characters (120).
*   `max_content_length: u256` — Hard ceiling on content characters (4000).
*   `rule_exists: TreeMap[u256, bool]` — Existence map.
*   `rule_title: TreeMap[u256, str]` — Cleaned title.
*   `rule_content: TreeMap[u256, str]` — Full text of the policy rule.
*   `rule_content_hash: TreeMap[u256, str]` — SHA-256 digest of content.
*   `rule_author: TreeMap[u256, Address]` — Transaction sender who registered the rule.
*   `rule_version: TreeMap[u256, u256]` — Version counter (initial: 1).
*   `rule_status: TreeMap[u256, str]` — State enum: `"ACTIVE"`, `"SUPERSEDED"`, `"DEPRECATED"`.
*   `rule_conflicts_count: TreeMap[u256, u256]` — Count of active direct conflicts.
*   `content_hash_to_rule_id: TreeMap[str, u256]` — Deduplication mapping.
*   `edge_exists: TreeMap[str, bool]` — Edge existence indexed by `"{min_id}:{max_id}"`.
*   `edge_relation: TreeMap[str, str]` — Relationship enum: `"SUPERSEDES"`, `"DIRECT_CONFLICT"`, `"COMPATIBLE"`, `"AMBIGUOUS"`.
*   `edge_assessed_version_a: TreeMap[str, u256]` — Version of rule A when assessed.
*   `edge_assessed_version_b: TreeMap[str, u256]` — Version of rule B when assessed.
*   `edge_assessed_by: TreeMap[str, Address]` — Caller who triggered assessment.
*   `edge_reason: TreeMap[str, str]` — Bounded summary justification (max 200 chars).

---

## 4. State Machine & Invariants

### Rule State Transitions:
```
  [ REGISTER ]
       │
       ▼
   ( ACTIVE ) ────[ assess_relationship -> SUPERSEDES ]────> ( SUPERSEDED )
       │                                                             │
       └──────────────────[ deprecate_rule ]────────────────────────>▼
                                                               ( DEPRECATED )
```

### Invariants:
1.  **Deduplication:** A rule with identical content cannot be registered twice (`RULE_CONTENT_ALREADY_REGISTERED`).
2.  **Symmetry:** Edge between `(A, B)` and `(B, A)` maps to the exact same canonical storage slot `"{min(A,B)}:{max(A,B)}"`.
3.  **Supersession Directionality:** When a supersession is established, the newer rule (higher ID) supersedes the older rule (lower ID), transitioning the older rule to `SUPERSEDED`.
4.  **Conflict Accounting:** When a `DIRECT_CONFLICT` is confirmed, both rules increment their `conflicts_count`. If a reassessment resolves a conflict to `COMPATIBLE` or `SUPERSEDES`, both counters decrement.
5.  **Fail-Closed Immutability:** An `AMBIGUOUS` outcome never modifies rule status, never increments conflict counts, and leaves clean rules intact.

---

## 5. Equivalence Principle & Consensus Boundary

The contract leverages `gl.eq_principle.prompt_comparative` with strict effect-alignment:

*   **Consequential Fields:** Must match exact enum value (`"SUPERSEDES"`, `"DIRECT_CONFLICT"`, `"COMPATIBLE"`, or `"AMBIGUOUS"`).
*   **Diagnostic Fields:** The `reason` field conveys explanatory commentary; linguistic variations in wording are equivalent under consensus as long as the verdict matches.
