# Threat Model

## Intended assets
- Synthetic UTF-8 application-test data and JSON event fixtures.
- The integrity of an encoded envelope during ordinary test-data handling.

## Abuse cases and controls

| Abuse case | Control | Residual risk |
|---|---|---|
| Attempt to process executable/binary files | Only text-oriented extensions and strict UTF-8 decoding | Inline text can still describe arbitrary content; keep fixtures benign |
| Oversized input | 256 KiB input and bounded transform-chain limits | Memory use should still be considered in future service wrappers |
| Malformed envelope | Version, format, scope, transform and digest validation | Local utility, not a hardened multi-tenant service |
| Accidental data corruption | SHA-256 digest checks | Unkeyed SHA-256 is not authentication and can be recomputed |
| Misuse as encryption | Explicit warning in metadata and docs | Users may still misunderstand encoding as confidentiality |
| Code execution after decode | No execution, shell, subprocess, dynamic import or binary-loader API | Downstream applications must not execute decoded output |

## Trust boundaries
- User-supplied text and local text files are untrusted data.
- Envelope JSON is untrusted until structural and digest validation completes.
- Output remains data and must not be passed to an interpreter or executable loader.

## Out of scope
- Shellcode or executable payload generation.
- Malware packers, polymorphic code, process injection or persistence.
- Antivirus/EDR bypass, signature evasion, stealth or exploit delivery.
- Binary encoding, dynamic loading, remote execution or network transport.
