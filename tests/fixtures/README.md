# Synthetic regression fixtures

These two intentionally small synthetic systems demonstrate local analysis and report generation without credentials, network access, real model calls or execution of target code.

| Fixture | Inputs | Generated report | Walkthrough |
| --- | --- | --- | --- |
| Support | [Single repository](single-repo/support/) | [Provisional report](reports/support-report.md) | [Support assessment](support-assessment.md) |
| Marketing + shared controls | [TypeScript application](multi-repo/marketing/) and [Python shared controls](multi-repo/shared/) | [Provisional report](reports/marketing-report.md) | [Marketing assessment](marketing-assessment.md) |

From the Risk Evidence checkout, after installation:

```sh
python tests/fixtures/generate_reports.py --output tests/fixtures/reports
```

The generator uses temporary external storage and actual staged validation, commits, provisional seal and report rendering. Manually curated source interpretations cover only selected findings; all uninvestigated signals remain explicitly undetermined. These are tests and demonstrations of contracts, not production assurance.
