import copy
import unittest
from risk_evidence.contracts import EvidenceError
from risk_evidence.function_findings import catalog, markdown_report, signals, validate_findings

SHA="a"*40

def record(eid, function, classification, source_type):
    return {"schema_version":"1.0","id":eid,"revision":1,"identity_key":eid,
            "category":"risk_management","type":"kill_switch","description":"Fixture evidence",
            "claim":"Fixture only","entity_ids":[function],"classification":classification,
            "sources":[{"source_id":"repo","path":"fixture.py","source_type":source_type,
                        "content_hash":"b"*64,"commit":SHA,"line_start":1,"line_end":2}],
            "extraction_method":"fixture","extracted_at":"2026-12-22T00:00:00Z",
            "extraction_confidence":"high","related_evidence_ids":[],"limitations":[],"questions":[],"attributes":{}}

def base():
    inventory={"entities":[{"id":"draft","type":"ai_function","name":"Draft reply"},
                          {"id":"pay","type":"ai_function","name":"Initiate payment"}]}
    manifest={"schema_version":"1.0","taxonomy_version":"1.0","tool_version":"0.1.0","skill_version":"1.0",
              "run_id":"run1","system_id":"demo","started_at":"2026-12-22T00:00:00Z","completed_at":None,
              "state":"pending","config_hash":"c"*64,"config":{},"repositories":[{"id":"repo","commit":SHA}],
              "additional_evidence":[],"harness":None,"model":None,"scope":{},"categories_inspected":[],
              "categories_skipped":[],"limitations":[],"errors":[],"tools":[]}
    entries=[]
    for function in ("draft","pay"):
        for signal in signals():
            entries.append({"function_id":function,"signal_id":signal,"status":"could_not_be_determined",
                            "applicability":"unknown","finding":"Not inspected in synthetic fixture",
                            "proof":[],"context":{"review_date":"2026-12-22","scope":[],
                            "scope_complete":False,"out_of_scope":["Not inspected"],"limitations":["No evidence collected"]},
                            "method":{"found_by":"tool","tool_or_person":"Fixture","human_review":"not_checked","reviewer":None,"review_date":None},
                            "test":{"result":"not_observed","tested_version":None,"executed_on":None,"same_version":"not_applicable","notes":""},"conflicting":False})
    report={"schema_version":"1.0","catalog_version":catalog()["version"],"system_id":"demo","run_id":"run1","findings":entries}
    return report,inventory,[],manifest

def setup_found(args, function="pay", tested=False):
    report,_,records,_=args
    entry=next(e for e in report["findings"] if e["function_id"]==function and e["signal_id"]=="Q02.stop_without_release")
    records.append(record("ev-direct",function,["implemented","integrated"],"code"))
    entry["applicability"]="applicable"
    entry["status"]="found_but_not_tested"
    entry["finding"]="Stop read from fixture code"
    entry["context"]["scope"]=[{"source_id":"repo","commit":SHA,"locations":["fixture.py"],
                               "production_alignment":"unknown","production_evidence_ids":[]}]
    entry["context"]["scope_complete"]=True
    entry["proof"]=[{"evidence_id":"ev-direct","role":"direct","applicability":"Fixture function path"}]
    if tested:
        records.append(record("ev-test",function,["test_observed"],"test_report"))
        entry["proof"].append({"evidence_id":"ev-test","role":"test_execution","applicability":"Fixture execution"})
        entry["test"]={"result":"failed","tested_version":SHA,"executed_on":"2026-12-22","same_version":"yes","notes":"Stop test failed"}
        entry["status"]="found_and_tested"
    return entry

class FindingsTests(unittest.TestCase):
    def test_catalog_coverage(self):
        self.assertEqual(len(catalog()["groups"]),19)
        self.assertEqual(len(signals()),66)
        self.assertEqual(len(validate_findings(*base())["findings"]),132)

    def test_legacy_catalog_and_separate_evidence_requests(self):
        from risk_evidence.dispositions import projection
        from risk_evidence.evidence_requests import requests
        self.assertEqual(len(signals("insurer-v1.0")),46)
        args=base();row=setup_found(args);row.update(status="could_not_be_determined",mechanism_state="absent_on_inspected_path",inspection_state="inconclusive")
        row["context"]["limitations"]=["Need deployed stop configuration"]
        validate_findings(*args)
        p=projection(row)
        self.assertEqual(p["source_observation"],row["finding"])
        self.assertIn("Need deployed stop configuration",p["follow_up"])
        gap=args[0]["findings"][0];gap.update(collection_issue="proof_scope_mismatch",mechanism_state="unknown",inspection_state="not_inspected")
        validate_findings(*args)
        self.assertEqual(projection(gap)["collection_state"],"validation_failed")
        req=requests([row,gap]);self.assertEqual({r["kind"] for r in req},{"scanner_follow_up","additional_evidence"})

    def test_uninvestigated_rows_not_negative_evidence(self):
        from risk_evidence.dispositions import projection
        row=base()[0]["findings"][0]
        row={**row,"status":"could_not_be_determined","finding":"Need CI execution record"}
        for state,expected in (("external_only","pending_evidence"),("inconclusive","inconclusive"),
                               ("not_inspected","not_assessed")):
            with self.subTest(state=state):
                self.assertEqual(projection({**row,"inspection_state":state})["evidence_disposition"],expected)

    def test_missing_and_duplicate_rows(self):
        args=base(); args[0]["findings"].pop()
        with self.assertRaisesRegex(EvidenceError,"missing"): validate_findings(*args)
        args=base(); args[0]["findings"].append(copy.deepcopy(args[0]["findings"][0]))
        with self.assertRaisesRegex(EvidenceError,"duplicate"): validate_findings(*args)

    def test_not_found_vs_unknown(self):
        args=base(); entry=args[0]["findings"][0]; entry["status"]="not_found"; entry["applicability"]="applicable"
        with self.assertRaisesRegex(EvidenceError,"adequate"): validate_findings(*args)
        entry["context"]["scope_complete"]=True
        entry["context"]["scope"]=[{"source_id":"repo","commit":SHA,"locations":["fixture.py"],"production_alignment":"unknown","production_evidence_ids":[]}]
        validate_findings(*args)

    def test_cross_function_proof(self):
        args=base(); setup_found(args)
        args[2][0]["entity_ids"]=["draft"]
        with self.assertRaisesRegex(EvidenceError,"not explicitly linked"): validate_findings(*args)

    def test_tested_does_not_imply_pass(self):
        args=base(); entry=setup_found(args,tested=True)
        validate_findings(*args)
        rendered=markdown_report(*args[:3])
        self.assertIn("Stop test failed",rendered)
        self.assertIn("Observed in sources",rendered)
        self.assertIn("Test evidence: failed",rendered)
        self.assertIn("internal only",rendered)
        entry["test"]["same_version"]="unknown"
        with self.assertRaisesRegex(EvidenceError,"assessed version"): validate_findings(*args)

    def test_markdown_source_links_are_pinned_and_safe(self):
        from risk_evidence.findings_markdown import source_location, plain
        source={"source_id":"repo","path":"a [test].py","commit":"a"*40,
                "line_start":1,"line_end":3}
        url=source_location(source,{"repo":"https://github.com/example/repo.git"})
        self.assertIn("https://github.com/example/repo/blob/"+"a"*40+"/a%20%5Btest%5D.py#L1-L3",url)
        self.assertNotIn("](",source_location(source,{"repo":"https://github.com@example.com/repo"}))
        self.assertNotIn("](",source_location({**source,"commit":"main"},{"repo":"https://github.com/example/repo"}))
        self.assertEqual(plain("a|b <tag>"),r"a\|b &lt;tag&gt;")

    def test_test_definition_not_execution(self):
        args=base(); setup_found(args,tested=True)
        args[2][1]["classification"]=["test_defined"]
        with self.assertRaisesRegex(EvidenceError,"definition alone"): validate_findings(*args)

    def test_deployment_and_human_check_need_support(self):
        args=base(); entry=setup_found(args)
        entry["context"]["scope"][0]["production_alignment"]="confirmed_match"
        with self.assertRaisesRegex(EvidenceError,"requires proof"): validate_findings(*args)
        entry["context"]["scope"][0]["production_alignment"]="unknown"
        entry["method"]["human_review"]="checked"
        with self.assertRaisesRegex(EvidenceError,"reviewer and date"): validate_findings(*args)

    def test_context_commit_must_match(self):
        args=base(); entry=setup_found(args)
        entry["context"]["scope"][0]["commit"]="wrong"
        with self.assertRaisesRegex(EvidenceError,"scope commit"): validate_findings(*args)

    def test_company_statement_not_direct(self):
        args=base(); entry=setup_found(args)
        args[2][0]["classification"]=["documented"]; args[2][0]["sources"][0]["source_type"]="documentation"
        with self.assertRaisesRegex(EvidenceError,"direct proof"): validate_findings(*args)
        entry["proof"][0]["role"]="company_statement"
        entry["status"]="stated_by_company_only"
        validate_findings(*args)

    def test_not_applicable_requires_proof(self):
        args=base(); entry=args[0]["findings"][0]
        entry["status"]=None; entry["applicability"]="not_applicable"
        with self.assertRaisesRegex(EvidenceError,"explicit scope evidence"): validate_findings(*args)

if __name__=="__main__": unittest.main()
