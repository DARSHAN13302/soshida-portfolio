# USB Device Control & Monitoring Framework (USB Sentinel)

**Release:** 0.2.0-alpha  
**Category:** Defensive endpoint visibility · removable media  
**Status:** Local prototype; simulation-only policy evaluation

USB Sentinel is a local-first prototype for observing USB storage inventory and connection changes without changing endpoint configuration.

## Implemented

- Read-only inventory through Linux sysfs and a fixed Windows CIM query.
- Bounded connect/disconnect polling with JSONL event output.
- VID/PID and optional SHA-256 serial-fingerprint allow/deny policy evaluation.
- Block rules take precedence; the example policy defaults to deny.
- Tests and CI workflow are included in the source package.

## Explicit limitations

This prototype does **not** disable or lock USB ports, unmount media, inspect file contents, install drivers, change Group Policy, or enforce endpoint policy. Policy outcomes are marked simulation-only. Physical USB-device validation and native Windows validation remain pending.

## Validation

- 7 automated tests passed locally.
- Python compile and editable-install checks passed.
- CLI and synthetic policy evaluation passed.

These checks do not establish physical-device compatibility, detection completeness or production readiness.

## Source

[Download USB Sentinel 0.2.0-alpha source ZIP](usb-device-control-monitoring-framework-0.2.0-alpha.zip)

The archive contains the Python package, tests, example policy and inventory fixtures, CI workflow, license, privacy/security notes, threat model and validation record.
