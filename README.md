# Soshida — Cybersecurity & Security Automation Portfolio

Public portfolio: https://darshan13302.github.io/soshida-portfolio/

This repository hosts a static portfolio and selected project source trees. The current focus is defensive cybersecurity, endpoint visibility, and safe security tooling.

## Featured security projects

### USB Sentinel — USB Device Control & Monitoring Framework
Read-only USB-storage inventory, bounded connection monitoring, JSONL events, and policy evaluation in simulation-only mode.

- Source: [projects/usb-device-control-monitoring-framework](projects/usb-device-control-monitoring-framework/)
- Documentation: [README](projects/usb-device-control-monitoring-framework/README.md)
- Release: 0.2.0-alpha
- Validation: 7 local tests; native Windows and physical USB validation remain pending.
- Scope: does not disable ports, block file operations, or enforce endpoint policy.

### Payload Lab — Custom Payload Encoder & Obfuscation Framework
Reversible UTF-8 text and JSON transformations, versioned envelopes, and SHA-256 corruption checks for synthetic data fixtures.

- Source: [projects/custom-payload-encoder-obfuscation-framework](projects/custom-payload-encoder-obfuscation-framework/)
- Documentation: [README](projects/custom-payload-encoder-obfuscation-framework/README.md)
- Release: 0.1.0-alpha
- Validation: 16 local tests.
- Scope: text/JSON only; no executable payloads, shellcode generation, code injection, or AV/EDR evasion.

## Validation and delivery

Pull requests and pushes to `main` run:
- Static portfolio metadata, accessibility, link and project-card checks.
- Both Python test suites across Python 3.10–3.13.
- Compile and installed CLI smoke checks.
- Dependabot update checks for Python and GitHub Actions.

The validation statements above describe local prototype tests. CI results are recorded separately in GitHub Actions. Passing tests do not establish a security audit, production readiness, native OS compatibility or formal certification.

See [projects/README.md](projects/README.md) and [release checksums](projects/SHA256SUMS_v3.txt).
