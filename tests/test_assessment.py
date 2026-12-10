import json
import pytest
from tests.harness import gl_mock, MockAddress, MockU256
from contracts.PolicyConflictRegistry import PolicyConflictRegistry


@pytest.fixture
def registry_with_rules():
    gl_mock.message.sender_address = MockAddress("0xaaaa111122223333444455556666777788889999")
    reg = PolicyConflictRegistry()

    # Rule 1: Treasury standard procedure
    reg.register_rule(
        title="Treasury Voting Threshold",
        content="Any treasury transfer exceeding 50,000 USD must be approved through an on-chain tokenholder vote requiring 7 days notice.",
    )
    # Rule 2: Emergency Council transfer powers
    reg.register_rule(
        title="Emergency Council Authority",
        content="The Emergency Security Council has the unilateral power to instantly transfer up to 100,000 USD from treasury within 24 hours without tokenholder vote.",
    )
    # Rule 3: Grants committee guidelines (Orthogonal scope)
    reg.register_rule(
        title="Community Grants Program",
        content="Community micro-grants under 5,000 USD are distributed monthly by the grants review team based on public milestone completion.",
    )
    # Rule 4: Updated Treasury Bylaw (Supersedes Rule 1)
    reg.register_rule(
        title="Treasury Voting Threshold v2",
        content="This rule supersedes all prior spending limits. Any treasury transfer exceeding 25,000 USD must be approved through an on-chain vote.",
    )
    return reg


def test_assess_direct_conflict_increments_counters(registry_with_rules):
    reg = registry_with_rules

    # Mock model finding direct conflict between Rule 1 and Rule 2
    gl_mock.nondet.mock_response = json.dumps({
        "verdict": "DIRECT_CONFLICT",
        "reason": "Rule 1 mandates a 7-day vote for spends >$50k, while Rule 2 grants immediate unvoted access to $100k."
    })

    verdict = reg.assess_relationship(MockU256(1), MockU256(2), "DIRECT_CONFLICT")
    assert verdict == "DIRECT_CONFLICT"

    # Both rules should now have conflict count = 1
    r1 = reg.get_rule(MockU256(1))
    r2 = reg.get_rule(MockU256(2))
    assert r1["conflicts_count"] == 1
    assert r2["conflicts_count"] == 1

    assert reg.is_rule_clean(MockU256(1)) is False
    assert reg.is_rule_clean(MockU256(2)) is False

    # Check relationship view
    rel = reg.get_relationship(MockU256(1), MockU256(2))
    assert rel["assessed"] is True
    assert rel["relation"] == "DIRECT_CONFLICT"
    assert "Rule 1 mandates" in rel["reason"]
    assert reg.get_total_edges() == 1


def test_assess_compatible_maintains_clean_state(registry_with_rules):
    reg = registry_with_rules

    # Mock model finding compatible between Rule 1 and Rule 3
    gl_mock.nondet.mock_response = json.dumps({
        "verdict": "COMPATIBLE",
        "reason": "Rule 1 governs major treasury spending, whereas Rule 3 governs small community micro-grants."
    })

    verdict = reg.assess_relationship(MockU256(1), MockU256(3), "COMPATIBLE")
    assert verdict == "COMPATIBLE"

    r1 = reg.get_rule(MockU256(1))
    r3 = reg.get_rule(MockU256(3))
    assert r1["conflicts_count"] == 0
    assert r3["conflicts_count"] == 0

    assert reg.is_rule_clean(MockU256(1)) is True
    assert reg.is_rule_clean(MockU256(3)) is True

    rel = reg.get_relationship(MockU256(1), MockU256(3))
    assert rel["relation"] == "COMPATIBLE"


def test_assess_supersedes_transitions_older_rule(registry_with_rules):
    reg = registry_with_rules

    # Mock model finding Rule 4 supersedes Rule 1
    gl_mock.nondet.mock_response = json.dumps({
        "verdict": "SUPERSEDES",
        "reason": "Rule 4 explicitly states it supersedes all prior spending limits established in Rule 1."
    })

    verdict = reg.assess_relationship(MockU256(1), MockU256(4), "SUPERSEDES")
    assert verdict == "SUPERSEDES"

    # Older Rule 1 must transition to SUPERSEDED
    r1 = reg.get_rule(MockU256(1))
    r4 = reg.get_rule(MockU256(4))
    assert r1["status"] == "SUPERSEDED"
    assert r4["status"] == "ACTIVE"

    # Rule 1 is no longer clean because it is SUPERSEDED
    assert reg.is_rule_clean(MockU256(1)) is False
    assert reg.is_rule_clean(MockU256(4)) is True


def test_canonical_key_symmetry(registry_with_rules):
    reg = registry_with_rules

    gl_mock.nondet.mock_response = json.dumps({
        "verdict": "COMPATIBLE",
        "reason": "Symmetric test check."
    })

    # Calling with (2, 3) should produce the same edge record as calling with (3, 2)
    reg.assess_relationship(MockU256(2), MockU256(3), "COMPATIBLE")

    rel_forward = reg.get_relationship(MockU256(2), MockU256(3))
    rel_reverse = reg.get_relationship(MockU256(3), MockU256(2))

    assert rel_forward["pair_key"] == "2:3"
    assert rel_reverse["pair_key"] == "2:3"
    assert rel_forward["relation"] == rel_reverse["relation"] == "COMPATIBLE"
