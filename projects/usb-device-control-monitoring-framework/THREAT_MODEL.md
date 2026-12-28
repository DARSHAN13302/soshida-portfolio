# Threat Model

## Assets
- Local removable-media inventory and connection-event records.
- Operator-authored policy files and policy-decision outputs.
- Host availability and integrity.

## Trust boundaries
- Kernel/sysfs/CIM output is untrusted input.
- Local policy JSON is selected and maintained by the operator.
- Reports may expose device and mount metadata and should be protected.

## Threats and controls

| Threat | Current control | Residual risk |
|---|---|---|
| Unknown removable storage | Default-deny policy evaluation | Decision is simulated; OS access is not blocked |
| Cloned or spoofed VID/PID | Optional serial fingerprint match | USB identifiers can be spoofed; no cryptographic device identity |
| Serial disclosure | Store a SHA-256 serial fingerprint, not the raw serial | Hash remains linkable and should be treated as sensitive metadata |
| Malformed OS metadata | Defensive parsing and bounded external query | Platform-specific edge cases need native testing |
| Brief device insertion | Bounded snapshot polling | Connections between polling intervals can be missed |
| Malicious or altered policy | Explicit local policy path | Policy signing and trusted distribution are not implemented |
| Misinterpretation of DENY | Output labels SIMULATION_ONLY | Consumers could still mistakenly assume enforcement |

## Out of scope
- USB port disablement, forced unmount, write blocking, file quarantine, and DLP enforcement.
- Malware scanning, file-content inspection, network telemetry, and fleet management.
- Kernel tampering detection, device firmware trust, and hardware attestation.
