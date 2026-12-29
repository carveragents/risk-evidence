"""Summarize or refresh the four pinned public examples from local baseline bundles."""
import argparse
import io
import json
from pathlib import Path
import shutil
import tempfile
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from risk_evidence import assessment, disclosure
from risk_evidence.contracts import read_json
from risk_evidence.insurer_package import verify, ONTOLOGY_MEMBERS
from risk_evidence.ontology_package import snapshot, overview
from risk_evidence.systems import resolve_system
from risk_evidence.workflow import Workflow, now, require

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "examples/public/reports"
SYSTEMS = ("airline-risk","executive-risk","trading-risk","crm-risk")
PAGES = (ROOT/"README.md", ROOT/"examples/README.md", ROOT/"examples/public/README.md")


def package(system):
    old = read_json(REPORTS/system/"manifest.json")["repositories"][0]
    with Workflow(resolve_system(system), historical=True, readonly=True) as w:
        run = w.registry.runs()[0]
        require(run["status"] in ("sealed","provisional"), f"{system}: latest scan unfinished")
        _, doc, events, _ = assessment.select(w,run["id"],"baseline")
        require(len(doc["sources"])==1 and doc["analysis_mode"]=="flow_first", "Expected a single public source")
        source = doc["sources"][0]
        require(source["commit"]==old["commit"] and source["url"].removesuffix(".git")==old["url"].removesuffix(".git")
                and source["working_tree"]["dirty"] is False, f"{system}: checkout differs from public pin")
        meta = {"package_id":"pkg-"+uuid4().hex,"created_at":now()}
        files = disclosure.brief_package_files(doc,events,"Insurance firm",True,meta["package_id"],meta["created_at"],portable=True,
                                               ontology=snapshot(w.registry.db,run["id"],doc))
    buffer = io.BytesIO()
    with ZipFile(buffer,"w",compression=ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name,data)
    brief = json.loads(files["assessment.json"])
    with ZipFile(buffer) as z:
        verify(z,brief,meta)
    return files,buffer.getvalue(),assessment_counts(files)


def assessment_counts(files):
    brief = json.loads(files["assessment.json"])
    links = [link for r in brief["risks"] for link in r["control_assessments"]]
    counts = [len(brief[k]) for k in ("functions","workflows","risks","requests","controls")]
    counts.extend([sum(l["action_id"] is not None for l in links),
                   sum(l["action_id"] is None for l in links),
                   len(json.loads(files["test-objectives.json"])["objectives"])])
    return counts


def updated_page(page,packages):
    lines = page.read_text().splitlines(keepends=True)
    for system,(_,_,counts) in packages.items():
        matches = [i for i,line in enumerate(lines) if line.startswith("| [") and f"reports/{system}/brief.md" in line]
        require(len(matches)==1,f"Missing or ambiguous row for {system} in {page}")
        i = matches[0]
        fields = lines[i].split("|")
        f,w,r,q,c,a,u,t = counts
        fields[3:-2] = [f" {f} / {w} ",f" {r} / {q} ",f" {c} / {a} / {u} ",f" {t} "]
        lines[i] = "|".join(fields)
    text = "".join(lines)
    if page in (ROOT/"README.md", ROOT/"examples/README.md"):
        reports = REPORTS.relative_to(page.parent).as_posix()
        require(text.count("<!-- ontology:start -->") == text.count("<!-- ontology:end -->") == 1
                and text.index("<!-- ontology:start -->") < text.index("<!-- ontology:end -->"),
                f"Missing or misplaced ontology markers in {page}")
        before, rest = text.split("<!-- ontology:start -->")
        _, after = rest.split("<!-- ontology:end -->")
        snapshots = {s:json.loads(files["ontology.json"]) for s,(files,_,_) in packages.items()}
        rows = ["<!-- ontology:start -->", "## Domain ontologies", "",
                "Each public example includes the ontology used by its scan. Open the report for definitions, source references and ambiguous boundaries. The JSON contains the full graph and its mapping to assessment nodes.", "",
                "Discovery can group several concepts into one business function or identify additional workflows. This can change the counts in the assessment.", "",
                "| Ontology report | Version | State at scan | Concepts | Relationships | Ambiguities | Contradictions | Data |",
                "| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |"]
        for system,data in snapshots.items():
            counts = [len(data["graph"][k]) for k in ("concepts","relationships","ambiguities","contradictions")]
            folder = f"{reports}/{system}"
            rows.append(f"| [{system}]({folder}/ontology.md) | {data['version']} | "
                        + data["state_at_scan"].lower().replace("_"," ") + " | " + " | ".join(map(str,counts))
                        + f" | [JSON]({folder}/ontology.json) · [Schema]({folder}/ontology.schema.json) |")
        rows.extend(["", "### Executive assistant hierarchy", "",
                     *overview(snapshots["executive-risk"]), "<!-- ontology:end -->"])
        text = before + "\n".join(rows) + after
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace",action="store_true",help="Back up old examples, save ZIPs and update the three README tables")
    args = parser.parse_args()
    packages = {s:package(s) for s in SYSTEMS}
    print("System             Func  Workflows  Risks  Requests  Controls  Assessed  Unassessed  Objectives")
    for system,(_,_,counts) in packages.items():
        print(f"{system:18}"+ "".join(f"{n:>{width}}" for n,width in zip(counts,(5,11,7,10,10,10,12,12))))
    if not args.replace:
        return
    pages = {p:updated_page(p,packages) for p in PAGES}
    output = ROOT/"risk-evidence-output"
    output.mkdir(exist_ok=True)
    batch = Path(tempfile.mkdtemp(prefix="public-",dir=output))
    print(f"ZIPs and backups: {batch}")
    for path in [*pages, *(REPORTS/s for s in SYSTEMS)]:
        backup = batch/"backup"/path.relative_to(ROOT)
        backup.parent.mkdir(parents=True,exist_ok=True)
        if path.is_dir():
            expected = set(packages[path.name][0])
            require(set(p.name for p in path.iterdir()) in (expected, expected-set(ONTOLOGY_MEMBERS))
                    and all(p.is_file() and not p.is_symlink() for p in path.iterdir()),
                    f"Unexpected files in {path}. Check package format before replacing.")
            shutil.copytree(path,backup)
        else:
            shutil.copy2(path,backup)
    for system,(files,data,_) in packages.items():
        (batch/f"{system}.zip").write_bytes(data)
        for name,content in files.items():
            dest = REPORTS/system/name
            require((dest.is_file() or name in ONTOLOGY_MEMBERS) and not dest.is_symlink(),f"Unexpected destination: {dest}")
            dest.write_bytes(content)
    for page,text in pages.items():
        page.write_text(text)


if __name__=="__main__":
    main()
