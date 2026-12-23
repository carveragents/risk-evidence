# Worked example: campaign assistant and shared controls

[Open the full generated provisional report](reports/marketing-report.md). This uses the actual report renderer and manually curated fixture analysis, not live model output or test execution.

## Register and index both repositories

From the project checkout after installation:

```sh
risk-evidence systems init --system example-marketing \
  --repo "$PWD/tests/fixtures/multi-repo/marketing" \
  --repo "$PWD/tests/fixtures/multi-repo/shared"
risk-evidence stage run index --system example-marketing
risk-evidence stage show index --system example-marketing
risk-evidence stage validate index --system example-marketing
```

The TypeScript application and Python control helper share one system-level index. The fixture has four indexed files and two distinct business functions.

## Run the analysis

For API mode, configure an accessible provider/model **before indexing**. For each stage below, inspect the output and resolve gaps before committing. If using a harness instead, replace `stage run STAGE` with `stage begin STAGE` and have the harness complete the draft.

```sh
SYSTEM=example-marketing
risk-evidence stage run semantic --system "$SYSTEM"
risk-evidence stage show semantic --system "$SYSTEM"
risk-evidence stage validate semantic --system "$SYSTEM"
risk-evidence stage commit semantic --system "$SYSTEM"

risk-evidence stage run discover --system "$SYSTEM"
risk-evidence stage show discover --system "$SYSTEM"
risk-evidence stage validate discover --system "$SYSTEM"
risk-evidence stage commit discover --system "$SYSTEM"

risk-evidence stage run capabilities --system "$SYSTEM"
risk-evidence stage show capabilities --system "$SYSTEM"
risk-evidence stage validate capabilities --system "$SYSTEM"
risk-evidence stage commit capabilities --system "$SYSTEM"

risk-evidence stage run controls --system "$SYSTEM"
risk-evidence stage show controls --system "$SYSTEM"
risk-evidence stage validate controls --system "$SYSTEM"
risk-evidence stage commit controls --system "$SYSTEM"

risk-evidence stage run evidence --system "$SYSTEM"
risk-evidence stage show evidence --system "$SYSTEM"
risk-evidence stage validate evidence --system "$SYSTEM"
risk-evidence stage commit evidence --system "$SYSTEM"
```

Do not blindly continue past a failed or incomplete stage. After review, explicit `--allow-partial` on relevant stages and seal is required to accept a provisional result.

## Key finding

| Function | Capability | Evidence |
| --- | --- | --- |
| Draft campaign copy | Return local text | [agent.ts:5–7](multi-repo/marketing/agent.ts#L5-L7) |
| Request simulated publish | Append to local queue | [agent.ts:8–10](multi-repo/marketing/agent.ts#L8-L10) |
| Shared control | Reject unapproved requests | [controls.py:3–5](multi-repo/shared/controls.py#L3-L5) |

The shared Python control exists but there is no observed integration with the TypeScript publishing path. The approval signal is therefore *could not be determined* rather than *found and tested*. No target code was executed; no production deployment is assumed.

After reviewing and committing all stages, seal:

```sh
risk-evidence seal commit --system "$SYSTEM"
risk-evidence stage runs --system "$SYSTEM"
# Replace RUN_ID with the run just sealed:
risk-evidence findings report --system "$SYSTEM" --run RUN_ID
```

For an intentionally provisional result, use `seal commit --allow-partial` only after review. For a free offline sample, run `python tests/fixtures/generate_reports.py --output tests/fixtures/reports`, which constructs the curated drafts and renders both reports through the real staged workflow.
