# Architectural Originality & Anti-Clone Analysis

## 1. Clone Abstraction Test

Stripping away domain terminology and branding, the core mechanism topology of `PolicyConflictRegistry` is:

```
[ Domain-Agnostic Mechanism Graph ]
Immutable State Commits ──> Pairwise Semantic Adjudication ──> Evolving Relational Graph (Nodes & Edges) ──> Deterministic Counters & Precedence Derivation
```

This topology fundamentally differs from:
1.  **Escrow / Bounty Archetypes** (`Fund -> Lock Evidence -> LLM Review -> Payout/Slash`): There are no escrow funds, bounties, or one-off payouts.
2.  **Oracle Feed Archetypes** (`Fetch URL -> Classify -> Store Advisory/Price`): There is no reliance on fragile third-party web scrapers in the critical decision path. The contract state itself acts as the authoritative knowledge base.

---

## 2. Comparison with Accepted References

| Dimension | `Concord` (Reference) | `PolicyConflictRegistry` (This Project) | Material Architectural Difference |
| :--- | :--- | :--- | :--- |
| **Proof Obligation** | Rule coherence in natural language proposals. | Governance conflict, constitutional supersession, and clean-rule verification for DAO execution engines. | Focuses on automated gatekeeping (`is_rule_clean`) for downstream protocol proposals. |
| **Edge Storage Model** | Simple relation mapping. | Canonical bidirectional symmetric edge storage (`min_id:max_id`) with version tracking (`assessed_version_a/b`). | Prevents duplicate directional edges and guarantees consistency regardless of argument order. |
| **Conflict Accounting** | State flag. | Dynamic active conflict counter (`rule_conflicts_count`) with automatic increment/decrement upon reassessment. | Enables O(1) query of rule viability without graph traversal. |
| **Supersession Precedence** | Manual precedence input. | Directional supersession where newer versioned rule (`max_id`) transitions older rule (`min_id`) to `SUPERSEDED`. | Eliminates subjective caller bias regarding which rule takes precedence. |
| **Content Deduplication** | None. | Direct index mapping `content_hash -> rule_id` via SHA-256. | Hard cryptographic guarantee against re-submitting identical policies. |

---

## 3. Reused Principles vs. Invented Mechanisms

*   **Reused Invariants:** Transaction sender authentication, effect-aligned consensus, hard input bounds, isolated prompt delimiters, defensive schema validation, safe fail-closed fallback.
*   **Invented Mechanism:** An on-chain, evolving governance semantic graph that links bylaws, tracks mutual conflicts via canonical pairing, dynamically decrements conflict counters upon resolution, and provides composable execution gates for DAO voting contracts.
