"""Preserve index-owned action sink identities and anchors in API drafts."""
from .discovery import anchor, surfaces, require


def reconcile_action_sinks(document, structural):
    """Restore exact anchors; omitted dispositions stay unresolved.

    Never infer a disposition or an action mapping from an anchor. Keep model
    citations as additional references, subject to the regular source validator.
    Duplicate IDs are ambiguous and must be rejected, not silently merged.
    """
    expected = {sid: anchor(f, s) for sid, (f, s) in
                surfaces(structural, {"action_sink"}).items()}
    rows = document["sinks"]
    require(isinstance(rows, list), "Action sinks must be an array")
    seen = set()
    restored = 0
    reconciled = []
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get("id"), str),
                "Action sink requires an ID")
        sid = row["id"]
        require(sid not in seen, "Duplicate action sink ID")
        seen.add(sid)
        if sid in expected:
            refs = row.get("sources", [])
            require(isinstance(refs, list), "Action sink sources must be an array")
            original = expected[sid]
            if original not in refs:
                restored += 1
                row = {**row, "sources": [original, *refs]}
        reconciled.append(row)
    missing = set(expected) - seen
    for sid in sorted(missing):
        reconciled.append({"id": sid, "sources": [expected[sid]],
                           "disposition": "unresolved", "action_ids": [],
                           "rationale": "API omitted this indexed action sink; review required."})
    document["sinks"] = reconciled
    return {"indexed_sinks": len(expected), "anchors_restored": restored,
            "omitted_sinks": len(missing)}
