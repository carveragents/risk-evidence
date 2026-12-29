"""Local SQLite registry. Stores accepted artifact hashes and observations, not source files."""
from contextlib import contextmanager
from pathlib import Path
import json
import sqlite3
from .contracts import EvidenceError, canonical

DDL = """
CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs(
 id TEXT PRIMARY KEY, config_hash TEXT NOT NULL, started TEXT NOT NULL,
 status TEXT NOT NULL, sealed TEXT, manifest TEXT
);
CREATE TABLE IF NOT EXISTS stages(
 run_id TEXT NOT NULL REFERENCES runs(id), name TEXT NOT NULL,
 status TEXT NOT NULL, inputs TEXT NOT NULL, artifacts TEXT NOT NULL,
 started TEXT NOT NULL, completed TEXT, harness TEXT, model TEXT,
 PRIMARY KEY(run_id,name)
);
CREATE TABLE IF NOT EXISTS ontology_versions(
 version INTEGER PRIMARY KEY, run_id TEXT NOT NULL REFERENCES runs(id),
 base_version INTEGER, created TEXT NOT NULL, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ontology_scan_inputs(
 run_id TEXT PRIMARY KEY REFERENCES runs(id), version INTEGER NOT NULL REFERENCES ontology_versions(version),
 state TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ontology_bindings(
 run_id TEXT PRIMARY KEY REFERENCES runs(id), version INTEGER NOT NULL REFERENCES ontology_versions(version)
);
CREATE TABLE IF NOT EXISTS ontology_events(
 id INTEGER PRIMARY KEY, version INTEGER NOT NULL REFERENCES ontology_versions(version),
 state TEXT NOT NULL, reviewer TEXT NOT NULL, reason TEXT NOT NULL, created TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS structural_cache(
 parser_version TEXT NOT NULL, language TEXT NOT NULL, content_hash TEXT NOT NULL,
 payload TEXT NOT NULL, PRIMARY KEY(parser_version,language,content_hash)
);
CREATE TABLE IF NOT EXISTS observations(
 run_id TEXT NOT NULL REFERENCES runs(id), evidence_id TEXT NOT NULL,
 revision INTEGER NOT NULL, semantic_hash TEXT NOT NULL, provenance_hash TEXT NOT NULL,
 record TEXT NOT NULL, PRIMARY KEY(run_id,evidence_id)
);
CREATE INDEX IF NOT EXISTS observations_evidence ON observations(evidence_id,revision);
"""

def encode(v):
    return canonical(v).decode("utf-8")

class Registry:
    def __init__(self, output, system_id, readonly=False):
        self.root = Path(output)
        if not readonly: self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = self.root / "registry.sqlite"
        if self.path.is_symlink():
            raise EvidenceError("Registry may not be a symlink")
        if readonly and not self.path.is_file():
            raise EvidenceError("No registry found; run index first")
        self.db = sqlite3.connect(self.path.as_uri()+"?mode=ro" if readonly else self.path,
                                  uri=readonly, timeout=30, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA busy_timeout=30000")
        try:
            if not readonly:
                self.db.executescript(DDL)
                with self.transaction():
                    self.db.execute("INSERT OR IGNORE INTO metadata VALUES ('system_id',?)",(system_id,))
                    self.db.execute("INSERT OR IGNORE INTO metadata VALUES ('schema_version','1')")
            metadata=dict(self.db.execute("SELECT key,value FROM metadata"))
            if metadata.get("system_id") != system_id:
                raise EvidenceError("Output directory is registered to a different system")
            if metadata.get("schema_version") != "1":
                raise EvidenceError("Unsupported registry schema version")
        except BaseException:
            self.db.close()
            raise

    def __enter__(self):
        return self
    def __exit__(self,*_):
        self.db.close()

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self.db.rollback()
            raise
        else:
            self.db.commit()

    def run(self, rid):
        row=self.db.execute("SELECT * FROM runs WHERE id=?",(rid,)).fetchone()
        if row is None: raise EvidenceError("Unknown run: "+rid)
        return dict(row)

    def runs(self):
        return [dict(row) for row in self.db.execute("SELECT * FROM runs ORDER BY started DESC,id DESC")]

    def stage(self, rid, name):
        row=self.db.execute("SELECT * FROM stages WHERE run_id=? AND name=?",(rid,name)).fetchone()
        if row is None: return None
        result=dict(row)
        for key in ("inputs","artifacts"): result[key]=json.loads(result[key])
        return result

    def stages(self,rid):
        self.run(rid)
        return [self.stage(rid,row[0]) for row in self.db.execute("SELECT name FROM stages WHERE run_id=? ORDER BY started,name",(rid,))]

    def record_stage(self,rid,name,status,inputs,artifacts,started,completed=None,harness=None,model=None):
        self.db.execute("""INSERT INTO stages VALUES (?,?,?,?,?,?,?,?,?)
            ON CONFLICT(run_id,name) DO UPDATE SET status=excluded.status, inputs=excluded.inputs,
            artifacts=excluded.artifacts, started=excluded.started, completed=excluded.completed,
            harness=excluded.harness, model=excluded.model""",
            (rid,name,status,encode(inputs),encode(artifacts),started,completed,harness,model))

    def cache_get(self,version,language,sha):
        row=self.db.execute("SELECT payload FROM structural_cache WHERE parser_version=? AND language=? AND content_hash=?",(version,language,sha)).fetchone()
        return json.loads(row[0]) if row else None

    def cache_put(self,version,language,sha,payload):
        self.db.execute("INSERT OR IGNORE INTO structural_cache VALUES (?,?,?,?)",(version,language,sha,encode(payload)))

    def observations(self,rid):
        self.run(rid)
        return [json.loads(r[0]) for r in self.db.execute("SELECT record FROM observations WHERE run_id=? ORDER BY evidence_id",(rid,))]

    def history(self,eid):
        return [{**dict(r),"record":json.loads(r["record"])} for r in self.db.execute(
            "SELECT * FROM observations WHERE evidence_id=? ORDER BY revision,run_id",(eid,))]
