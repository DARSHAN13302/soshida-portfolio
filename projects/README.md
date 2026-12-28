# Security project releases

This directory contains two independently packaged defensive-security alpha prototypes. Each ZIP contains its complete source tree, tests, CI workflow, documentation and example fixtures.

## USB Device Control & Monitoring Framework — USB Sentinel

- Release: `0.2.0-alpha`
- Scope: read-only USB-storage inventory using Linux sysfs and a fixed Windows CIM query, bounded connect/disconnect monitoring, JSONL event output, and VID/PID plus optional SHA-256 serial-fingerprint policy evaluation.
- Validation: 7 automated tests passed locally; compile, package installation, CLI and synthetic-policy checks passed.
- Boundary: policy results are simulation-only. The prototype does not disable USB ports, unmount media, inspect file contents, install drivers or enforce operating-system policy. Physical USB and native Windows validation remain pending.
- [Project notes](usb-device-control-monitoring-framework/README.md) · [Download source ZIP](usb-device-control-monitoring-framework/usb-device-control-monitoring-framework-0.2.0-alpha.zip)

## Custom Payload Encoder & Obfuscation Framework — Payload Lab

- Release: `0.1.0-alpha`
- Scope: reversible transformations for UTF-8 text and JSON fixtures (Base64, URL-safe Base64, hexadecimal, ROT13, reverse and percent encoding), a versioned JSON envelope and SHA-256 corruption checks.
- Validation: 16 automated tests passed locally.
- Boundary: data-only utility. It does not accept binary or executable payloads, generate shellcode, perform code injection, pack malware, evade AV/EDR, modify process memory or execute transformed content. Encodings are not encryption; a checksum is not authentication.
- [Project notes](custom-payload-encoder-obfuscation-framework/README.md) · [Download source ZIP](custom-payload-encoder-obfuscation-framework/custom-payload-encoder-obfuscation-framework-0.1.0-alpha.zip)

## Reproducibility and status

The ZIP archives are the authoritative source packages for these releases. Automated test results are local prototype validation, not proof of physical-device compatibility, native Windows support, production readiness, independent security audit or formal certification. See each package's `VALIDATION_STATUS.md`, `THREAT_MODEL.md` and `SECURITY.md` before use.
