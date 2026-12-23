# Contributing

Welcome. Contributions to source discovery, language adapters, evidence validation, reproducibility, safety and documentation are particularly useful.

1. Use Python 3.10 or later. Install the package in a virtual environment; optional standards dependencies are in `.[standards]`.
2. Keep the deterministic backend independent of model APIs and host-specific tools. Preserve stage admission and the external-storage boundary.
3. Add regression tests for changes. Use temporary directories and small synthetic fixtures; never execute analyzed code or make external network requests in tests (loopback-only integration tests are allowed).
4. Run `PYTHONPATH=src python3 -m unittest discover -s tests -v`. Also run with optional standards dependencies installed when possible.
5. Document API/schema changes, update the skill instructions if command contracts change, and describe evidence or security limitations. Preserve historical formats deliberately; do not silently change persisted semantics.
6. Submit small, reviewable changes with reproduction steps and test results. Do not include private repo data, prompts, registry content, evidence snapshots, or exported packages.

For security reports see [SECURITY.md](SECURITY.md).
