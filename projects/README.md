# Security Project Releases

The two alpha projects are available as both downloadable release archives and tracked source trees. Each project has a `pyproject.toml`, source package, pytest suite, security notes and validation record. The repository-level GitHub Actions workflow tests both source trees on Python 3.10–3.13 and checks the portfolio page.

## USB Device Control & Monitoring Framework — USB Sentinel

- Release: `0.2.0-alpha`
- Scope: read-only USB storage inventory, bounded connection/disconnection polling, JSONL event records, and VID/PID plus optional SHA-256 serial-fingerprint policy evaluation.
- Tests: 7 local test cases passed.
- Tracked source: [project directory](usb-device-control-monitoring-framework/), [Python package](usb-device-control-monitoring-framework/src/usb_sentinel/), [tests](usb-device-control-monitoring-framework/tests/).
- Download: [USB Sentinel source ZIP](usb-device-control-monitoring-framework/usb-device-control-monitoring-framework-0.2.0-alpha.zip).

**Maturity boundary:** policy decisions are simulation-only. The prototype does not disable USB ports, unmount media, inspect file contents, install drivers or enforce operating-system policy. Physical hardware and native Windows validation remain pending.

## Custom Payload Encoder & Obfuscation Framework — Payload Lab

- Release: `0.1.0-alpha`
- Scope: reversible transformations for UTF-8 text and JSON fixtures, a versioned JSON envelope and SHA-256 corruption checks.
- Tests: 16 local test cases passed.
- Tracked source: [project directory](custom-payload-encoder-obfuscation-framework/), [Python package](custom-payload-encoder-obfuscation-framework/src/payload_lab/), [tests](custom-payload-encoder-obfuscation-framework/tests/), [format specification](custom-payload-encoder-obfuscation-framework/docs/FORMAT.md).
- Download: [Payload Lab source ZIP](custom-payload-encoder-obfuscation-framework/custom-payload-encoder-obfuscation-framework-0.1.0-alpha.zip).

**Safety boundary:** this is a text/JSON data utility. It does not accept binary or executable payloads, generate shellcode, support code injection, pack malware, evade AV/EDR or execute transformed content. Encoding is not encryption, and SHA-256 here is not a keyed authentication mechanism.

## Reproducibility and status

The ZIP files preserve the tagged alpha release packages. The expanded source files are the editable working trees used by CI. Local test results are not proof of physical-device compatibility, production readiness, independent security audit or formal certification. Review each project's `THREAT_MODEL.md`, `SECURITY.md` and `VALIDATION_STATUS.md` before use.
