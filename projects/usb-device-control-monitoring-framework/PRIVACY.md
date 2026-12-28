# Privacy Notes

USB Sentinel collects only local device metadata needed for inventory and connection-event reporting: VID/PID, manufacturer/product strings when supplied by the operating system, device node, mount paths, and a SHA-256 fingerprint of the device serial where available.

Raw serial strings are not written to the report model. A serial hash is still potentially linkable metadata and must be handled as sensitive. The prototype does not upload data, use telemetry, or make network requests. Operators should protect local JSON/JSONL reports and remove them when no longer needed.
