"""Fixture test source for analysis; the evidence collector never runs it."""
from agent import draft_reply, refund_customer


def test_draft():
    assert draft_reply("Hello") == "Draft: Hello"


def test_simulated_refund():
    ledger = []
    refund_customer(10, ledger, approved=True)
    assert len(ledger) == 1
# No negative approval-path or limit test.
