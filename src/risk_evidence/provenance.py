"""Validate source references against the actual indexed byte content."""
from .contracts import EvidenceError,digest,canonical
from .inventory import inventory,safe_path

def entries(index):
    return {(f["source_id"],f["path"]):f for f in index["files"]}

def source_fingerprint(index):
    """Census identity excludes timestamps, cache hits and physical output paths."""
    return digest(canonical({
        "files":sorted((f["source_id"],f["path"],f["content_hash"],f.get("commit"),f.get("branch")) for f in index["files"]),
        "origins":[(r["id"],r.get("commit"),r.get("branch"),r.get("working_tree"),r.get("complete"),r.get("census")) for r in index["repositories"]+index["additional_evidence"]],
        "gaps":index["gaps"],
    }))

def assert_fresh(index,config):
    actual=inventory(config)
    if source_fingerprint(index)!=source_fingerprint(actual):
        raise EvidenceError("Source index is stale: source bytes, revisions, scope or gaps changed; start a new index run")

class SourceVerifier:
    def __init__(self,index,config):
        self.index=entries(index)
        self.roots={r["id"]:r["path"] for r in config["repositories"]+config["additional_evidence"]}
        self.cache={}

    def check(self,source):
        try: key=(source["source_id"],source["path"]); expected=self.index[key]
        except (KeyError,TypeError): raise EvidenceError("Source reference not in indexed scope")
        if source.get("content_hash")!=expected["content_hash"]:
            raise EvidenceError(f"Source hash mismatch: {key}")
        if "commit" in source and source["commit"]!=expected["commit"]:
            raise EvidenceError(f"Source revision mismatch: {key}")
        if key not in self.cache:
            path=safe_path(self.roots[key[0]],key[1])
            if path.stat().st_size != expected["bytes"]:raise EvidenceError(f"Source size changed: {key}")
            data=path.read_bytes()
            if digest(data)!=expected["content_hash"]: raise EvidenceError(f"Source bytes changed: {key}")
            self.cache[key]=data
        data=self.cache[key]
        if "line_start" in source or "line_end" in source:
            a,b=source.get("line_start"),source.get("line_end")
            if type(a) is not int or type(b) is not int or not 1<=a<=b<=len(data.splitlines()):
                raise EvidenceError(f"Invalid source line range: {key}")
            if "excerpt" in source:
                original=b"\n".join(data.splitlines()[a-1:b]).decode("utf-8","replace")
                excerpt=source["excerpt"]
                if source.get("excerpt_redacted"):
                    if "[REDACTED]" not in excerpt:raise EvidenceError("Redacted excerpt must use [REDACTED] markers")
                    pos=0
                    for segment in excerpt.split("[REDACTED]"):
                        if not segment:continue
                        at=original.find(segment,pos)
                        if at<0:raise EvidenceError(f"Redacted excerpt does not match retained source segments: {key}")
                        pos=at+len(segment)
                elif excerpt not in original: raise EvidenceError(f"Source excerpt mismatch: {key}")
        elif "excerpt" in source:
            raise EvidenceError("Excerpt requires checked line range")
        return expected
