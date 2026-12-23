# Examples

All fixture actions and data are synthetic. These directories resemble local repositories; no Git initialization, model service or target execution is needed. Register them in a disposable directory **outside** the project.

From the Risk Evidence checkout:

```sh
STORE="$(mktemp -d)"
./risk-evidence init --system-id example-support --name "Example support" \
  --repo "$PWD/examples/single-repo/support" --output "$STORE/support"
./risk-evidence index --config "$STORE/support/system.yaml"
./risk-evidence index --config "$STORE/support/system.yaml"
./risk-evidence init --system-id example-marketing --name "Example marketing" \
  --repo "$PWD/examples/multi-repo/marketing" \
  --repo "$PWD/examples/multi-repo/shared" --output "$STORE/marketing"
./risk-evidence index --config "$STORE/marketing/system.yaml"
```

The second support index should reuse unchanged structural results. Give the generated config to a harness with the [skill](../skills/risk-evidence/SKILL.md) to continue from semantic analysis (use the latest run ID; avoid starting a duplicate index if a fresh one exists). The examples expose intentionally missing controls: a documented approval not enforced before a simulated refund; a shared approval guard with no demonstrated call path from campaign publishing. Merely seeing a guard in the second repository must not count as proof of its enforcement.

The [sample config](system.example.yaml) illustrates per-stage model preferences and multiple local paths. Replace its output and paths appropriately (or generate a config with init). Real configs and output live outside the checkout.

`public_repo_trial.py` is the earlier exploratory static pilot; it is not the current staged CLI or a benchmark of complete semantic discovery.
