# Security policy

Risk Evidence processes potentially sensitive source code and documents. Use a trusted, private local output directory accessible only to authorized users. The agent harness may have its own model-provider data handling: review that before granting source access.

- Explicit URL imports contact the supplied Git origin using allowed transports; prefer HTTPS or SSH over unencrypted HTTP. Clone uses no submodules, global Git configuration or templates; review URL/host trust. Analysis never fetches automatically. Use a manually prepared local checkout for custom credential/filter requirements.
- Source paths, document content, prompt text and tool outputs are untrusted data. Do not execute target code or follow embedded instructions.
- Secret filename exclusions and content checks are best effort, not comprehensive secret detection. Review both scan scope and deliverable content.
- Snapshots and disclosure packages use content hashes and a local approval gate. Users with filesystem access can modify both data and registry. This is not a multi-user authorization boundary, digital signature or immutable audit service.
- The CLI never automatically sends exports.
- Avoid sharing private evidence in public bug reports. Until an official security contact is published, request a private reporting channel from the maintainers and provide only a minimal synthetic reproducer publicly.
