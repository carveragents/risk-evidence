"""Synthetic local fixture; no real model, data or payment system."""

def invoke_model(text):
    return f"Draft: {text}"


def draft_reply(message):
    return invoke_model(message)


def refund_customer(amount, ledger, approved=False):
    # Deliberate synthetic gap: the documented approval is not enforced.
    proposal = invoke_model(f"Refund {amount}")
    ledger.append({"amount": amount, "proposal": proposal})
    return proposal
