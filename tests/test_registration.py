import pytest
from tests.harness import gl_mock, MockAddress
from contracts.PolicyConflictRegistry import PolicyConflictRegistry


@pytest.fixture
def registry():
    gl_mock.message.sender_address = MockAddress("0xaaaa111122223333444455556666777788889999")
    return PolicyConflictRegistry()


def test_initial_state(registry):
    assert registry.get_total_rules() == 0
    assert registry.get_total_edges() == 0
    assert registry.get_owner() == "0xaaaa111122223333444455556666777788889999"


def test_register_rule_happy_path(registry):
    rule_id = registry.register_rule(
        title="Treasury Spending Limit",
        content="Any treasury expenditure exceeding 50,000 USD equivalent must be submitted as an on-chain proposal and approved with at least 60% voting majority.",
    )
    assert int(rule_id) == 1
    assert registry.get_total_rules() == 1

    rule = registry.get_rule(rule_id)
    assert rule["id"] == 1
    assert rule["title"] == "Treasury Spending Limit"
    assert rule["status"] == "ACTIVE"
    assert rule["version"] == 1
    assert rule["conflicts_count"] == 0
    assert rule["author"] == "0xaaaa111122223333444455556666777788889999"
    assert len(rule["content_hash"]) == 64
    assert registry.is_rule_clean(rule_id) is True


def test_register_rule_empty_title_reverts(registry):
    with pytest.raises(Exception) as exc_info:
        registry.register_rule(title="", content="Valid content that has enough length.")
    assert "INVALID_TITLE_LENGTH" in str(exc_info.value)


def test_register_rule_title_too_long_reverts(registry):
    long_title = "A" * 121
    with pytest.raises(Exception) as exc_info:
        registry.register_rule(title=long_title, content="Valid content that has enough length.")
    assert "INVALID_TITLE_LENGTH" in str(exc_info.value)


def test_register_rule_content_too_short_reverts(registry):
    with pytest.raises(Exception) as exc_info:
        registry.register_rule(title="Valid Title", content="Short")
    assert "INVALID_CONTENT_LENGTH" in str(exc_info.value)


def test_register_rule_content_too_long_reverts(registry):
    huge_content = "X" * 4001
    with pytest.raises(Exception) as exc_info:
        registry.register_rule(title="Valid Title", content=huge_content)
    assert "INVALID_CONTENT_LENGTH" in str(exc_info.value)


def test_register_duplicate_content_reverts(registry):
    content = "Unique content text describing an operational policy for multisig signers."
    registry.register_rule(title="Policy Alpha", content=content)

    with pytest.raises(Exception) as exc_info:
        registry.register_rule(title="Policy Beta with Same Content", content=content)
    assert "RULE_CONTENT_ALREADY_REGISTERED" in str(exc_info.value)


def test_register_multiple_rules_increments_counter(registry):
    r1 = registry.register_rule("Rule 1", "Content for rule 1 defining quorum requirements.")
    r2 = registry.register_rule("Rule 2", "Content for rule 2 defining delegation guidelines.")
    r3 = registry.register_rule("Rule 3", "Content for rule 3 defining emergency pause rules.")

    assert int(r1) == 1
    assert int(r2) == 2
    assert int(r3) == 3
    assert registry.get_total_rules() == 3
