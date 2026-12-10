import pytest
from tests.harness import gl_mock, MockAddress, MockU256
from contracts.PolicyConflictRegistry import PolicyConflictRegistry


@pytest.fixture
def registry():
    # Deploy as Owner
    gl_mock.message.sender_address = MockAddress("0xaaaa000000000000000000000000000000000000")
    reg = PolicyConflictRegistry()

    # Author A registers Rule 1
    gl_mock.message.sender_address = MockAddress("0xbbbb000000000000000000000000000000000000")
    reg.register_rule("Rule by Author B", "This rule establishes validator slashing rules.")

    return reg


def test_author_can_deprecate_own_rule(registry):
    reg = registry

    # Author B deprecates Rule 1
    gl_mock.message.sender_address = MockAddress("0xbbbb000000000000000000000000000000000000")
    reg.deprecate_rule(MockU256(1))

    r1 = reg.get_rule(MockU256(1))
    assert r1["status"] == "DEPRECATED"
    assert reg.is_rule_clean(MockU256(1)) is False


def test_owner_can_deprecate_any_rule(registry):
    reg = registry

    # Contract Owner deprecates Rule 1
    gl_mock.message.sender_address = MockAddress("0xaaaa000000000000000000000000000000000000")
    reg.deprecate_rule(MockU256(1))

    r1 = reg.get_rule(MockU256(1))
    assert r1["status"] == "DEPRECATED"


def test_unauthorized_caller_cannot_deprecate(registry):
    reg = registry

    # Random stranger attempts to deprecate Rule 1
    gl_mock.message.sender_address = MockAddress("0x9999000000000000000000000000000000000000")
    with pytest.raises(Exception) as exc_info:
        reg.deprecate_rule(MockU256(1))
    assert "UNAUTHORIZED_CALLER" in str(exc_info.value)

    # Status must remain ACTIVE
    r1 = reg.get_rule(MockU256(1))
    assert r1["status"] == "ACTIVE"


def test_cannot_deprecate_already_deprecated_rule(registry):
    reg = registry

    gl_mock.message.sender_address = MockAddress("0xbbbb000000000000000000000000000000000000")
    reg.deprecate_rule(MockU256(1))

    with pytest.raises(Exception) as exc_info:
        reg.deprecate_rule(MockU256(1))
    assert "RULE_ALREADY_DEPRECATED" in str(exc_info.value)


def test_cannot_deprecate_nonexistent_rule(registry):
    reg = registry

    gl_mock.message.sender_address = MockAddress("0xaaaa000000000000000000000000000000000000")
    with pytest.raises(Exception) as exc_info:
        reg.deprecate_rule(MockU256(999))
    assert "RULE_NOT_FOUND" in str(exc_info.value)


def test_cannot_assess_deprecated_rule(registry):
    reg = registry

    # Register Rule 2
    gl_mock.message.sender_address = MockAddress("0xbbbb000000000000000000000000000000000000")
    reg.register_rule("Rule 2", "Another rule covering protocol rewards distribution.")

    # Deprecate Rule 1
    reg.deprecate_rule(MockU256(1))

    with pytest.raises(Exception) as exc_info:
        reg.assess_relationship(MockU256(1), MockU256(2), "COMPATIBLE")
    assert "CANNOT_ASSESS_DEPRECATED_RULE" in str(exc_info.value)
