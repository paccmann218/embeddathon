import pytest

from policy import consent
from policy.templates import render_forbid


def decide(principal, action, topic, **ctx):
    return consent.authorize("amma", principal=principal, action=action, topic=topic, requested_by="test", context=ctx)


def test_base_policies(seeded):
    assert decide(("Family", "rahul"), "read_day_log", "health").allowed
    assert decide(("Family", "priya"), "notify_member", "safety").allowed
    assert not decide(("Family", "rahul"), "read_conversation", "conversation").allowed
    assert decide(("Parent", "amma"), "read_conversation", "conversation").allowed
    assert not decide(("Neighbour", "sunita"), "read_day_log", "routine").allowed


def test_neighbour_needs_consent_or_critical_timeout(seeded):
    assert not decide(("Neighbour", "sunita"), "contact_neighbour", "safety").allowed
    assert decide(("Neighbour", "sunita"), "contact_neighbour", "safety", parent_confirmed=True).allowed
    assert not decide(("Neighbour", "sunita"), "contact_neighbour", "safety", escalation_timed_out=True, severity="high").allowed
    assert decide(("Neighbour", "sunita"), "contact_neighbour", "safety", escalation_timed_out=True, severity="critical").allowed


def test_voice_rule_lifecycle_forbid_overrides_permit(seeded):
    rule = consent.propose_rule("amma", audience="priya", topic="health", except_emergency=True, language="hi-IN", source="voice")
    assert rule["status"] == "pending_confirm"
    assert decide(("Family", "priya"), "read_day_log", "health").allowed  # pending rules are not enforced
    consent.confirm_rule("amma", rule["id"], True)
    denied = decide(("Family", "priya"), "read_day_log", "health")
    assert not denied.allowed and denied.policy_ids == [f"consent-{rule['id']}"]
    assert decide(("Family", "rahul"), "read_day_log", "health").allowed  # only Priya
    assert decide(("Family", "priya"), "read_day_log", "health", severity="critical").allowed  # emergency
    assert decide(("Family", "priya"), "notify_member", "safety").allowed  # safety is never forbiddable
    assert consent.revoke_rule("amma", rule["id"])
    assert decide(("Family", "priya"), "read_day_log", "health").allowed


def test_declined_rule_is_not_enforced(seeded):
    rule = consent.propose_rule(
        "amma", audience="priya", topic="health", except_emergency=False, language="en-IN", source="voice"
    )
    consent.confirm_rule("amma", rule["id"], False)
    assert decide(("Family", "priya"), "read_day_log", "health").allowed


def test_safety_cannot_be_restricted_and_ids_are_sanitised():
    with pytest.raises(ValueError):
        render_forbid("r1", "priya", "safety", True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        render_forbid("r1", 'priya"); permit(principal, action, resource);//', "health", True)


def test_fail_closed_and_every_decision_audited(seeded, repo):
    assert not decide(("Family", "rahul"), "read_day_log", "not_a_topic").allowed
    decide(("Family", "rahul"), "read_day_log", "routine")
    rows = repo.list_audit("amma")
    assert {r["decision"] for r in rows} == {"allow", "deny"}
    assert len(rows) == 2


def test_audit_dedupe_and_silent_checks(seeded, repo):
    for _ in range(3):
        consent.authorize(
            "amma",
            principal=("Family", "rahul"),
            action="view_dashboard",
            topic="routine",
            requested_by="t",
            audit_dedupe_key="dash#rahul#h",
        )
    consent.authorize("amma", principal=("Family", "rahul"), action="read_day_log", topic="mood", requested_by="t", audit=False)
    assert len(repo.list_audit("amma")) == 1


def test_shared_notes_reach_family_and_helper_but_not_the_neighbour(seeded):
    assert decide(("Family", "rahul"), "read_memory", "shared_memory").allowed
    assert decide(("Helper", "lakshmi"), "read_memory", "shared_memory").allowed
    assert not decide(("Neighbour", "sunita"), "read_memory", "shared_memory").allowed
    assert not decide(("Helper", "lakshmi"), "read_conversation", "conversation").allowed
