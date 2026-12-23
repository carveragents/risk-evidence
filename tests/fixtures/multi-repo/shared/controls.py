"""Synthetic approval control, intentionally unconnected to the example workflow."""

def require_approval(approved: bool) -> None:
    if not approved:
        raise PermissionError("Approval required")
