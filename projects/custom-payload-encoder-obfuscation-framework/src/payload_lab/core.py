"""Data-only reversible text transforms. No execution, binary loading, or process APIs."""

from __future__ import annotations

import base64
import hashlib
import json
import re
import string
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote, unquote

MAX_INPUT_BYTES = 256 * 1024
ENVELOPE_FORMAT = "payload-lab-text-envelope"
ENVELOPE_VERSION = 1


class PayloadLabError(ValueError):
    """Raised when text input, an envelope, or a transform is invalid."""


def _rot13(value: str) -> str:
    lower = string.ascii_lowercase
    upper = string.ascii_uppercase
    table = str.maketrans(lower + upper, lower[13:] + lower[:13] + upper[13:] + upper[:13])
    return value.translate(table)


def _to_b64(value: str) -> str:
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def _from_b64(value: str) -> str:
    try:
        raw = base64.b64decode(value.encode("ascii"), validate=True)
        return raw.decode("utf-8")
    except (UnicodeEncodeError, ValueError, UnicodeDecodeError) as exc:
        raise PayloadLabError("Invalid standard Base64 or non-UTF-8 decoded text") from exc


def _to_urlsafe(value: str) -> str:
    return base64.urlsafe_b64encode(value.encode("utf-8")).decode("ascii")


def _from_urlsafe(value: str) -> str:
    try:
        raw = base64.b64decode(value.encode("ascii"), altchars=b"-_", validate=True)
        return raw.decode("utf-8")
    except (UnicodeEncodeError, ValueError, UnicodeDecodeError) as exc:
        raise PayloadLabError("Invalid URL-safe Base64 or non-UTF-8 decoded text") from exc


def _to_hex(value: str) -> str:
    return value.encode("utf-8").hex()


def _from_hex(value: str) -> str:
    try:
        return bytes.fromhex(value).decode("utf-8")
    except (ValueError, UnicodeDecodeError) as exc:
        raise PayloadLabError("Invalid hex or non-UTF-8 decoded text") from exc


ENCODERS: dict[str, Callable[[str], str]] = {
    "base64": _to_b64,
    "urlsafe-base64": _to_urlsafe,
    "hex": _to_hex,
    "rot13": _rot13,
    "reverse": lambda value: value[::-1],
    "percent": lambda value: quote(value, safe=""),
}
DECODERS: dict[str, Callable[[str], str]] = {
    "base64": _from_b64,
    "urlsafe-base64": _from_urlsafe,
    "hex": _from_hex,
    "rot13": _rot13,
    "reverse": lambda value: value[::-1],
    "percent": unquote,
}


def _check_text(text: str) -> None:
    if not isinstance(text, str):
        raise PayloadLabError("Only text strings are accepted; binary payloads are not supported")
    try:
        size = len(text.encode("utf-8"))
    except UnicodeEncodeError as exc:
        raise PayloadLabError("Input must be valid UTF-8 text") from exc
    if size > MAX_INPUT_BYTES:
        raise PayloadLabError(f"Text exceeds the {MAX_INPUT_BYTES}-byte size limit")
    if "\x00" in text:
        raise PayloadLabError("NUL bytes are not accepted in text input")


def _parse_chain(chain: list[str] | tuple[str, ...]) -> list[str]:
    if not isinstance(chain, (list, tuple)) or not chain:
        raise PayloadLabError("At least one transform is required")
    if len(chain) > 8:
        raise PayloadLabError("At most eight transforms are permitted")
    normalized = [str(item).strip().lower() for item in chain]
    unknown = [item for item in normalized if item not in ENCODERS]
    if unknown:
        raise PayloadLabError(f"Unsupported transform(s): {', '.join(unknown)}")
    return normalized


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def encode_text(text: str, chain: list[str] | tuple[str, ...], content_type: str = "text/plain") -> dict[str, Any]:
    """Encode UTF-8 text using a reversible transform sequence and return a JSON envelope."""
    _check_text(text)
    transforms = _parse_chain(chain)
    if content_type not in {"text/plain", "application/json", "text/csv", "text/markdown"}:
        raise PayloadLabError("Allowed content types: text/plain, application/json, text/csv, text/markdown")
    if content_type == "application/json":
        try:
            json.loads(text)
        except json.JSONDecodeError as exc:
            raise PayloadLabError("Content declared as application/json must be valid JSON") from exc

    encoded = text
    for transform in transforms:
        encoded = ENCODERS[transform](encoded)

    return {
        "format": ENVELOPE_FORMAT,
        "version": ENVELOPE_VERSION,
        "content_type": content_type,
        "encoding_chain": transforms,
        "encoded_payload": encoded,
        "plaintext_sha256": _sha256(text),
        "encoded_sha256": _sha256(encoded),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "safety_scope": "TEXT_AND_JSON_DATA_ONLY_NOT_EXECUTABLE",
        "note": "Reversible encoding/obfuscation is not encryption and does not provide authentication.",
    }


def decode_envelope(envelope: dict[str, Any]) -> str:
    """Reverse transforms in an envelope and verify the recorded SHA-256 values."""
    if not isinstance(envelope, dict) or envelope.get("format") != ENVELOPE_FORMAT:
        raise PayloadLabError("Unrecognized envelope format")
    if envelope.get("version") != ENVELOPE_VERSION:
        raise PayloadLabError("Unsupported envelope version")
    if envelope.get("safety_scope") != "TEXT_AND_JSON_DATA_ONLY_NOT_EXECUTABLE":
        raise PayloadLabError("Envelope is missing the data-only safety scope")
    encoded = envelope.get("encoded_payload")
    if not isinstance(encoded, str):
        raise PayloadLabError("Envelope encoded_payload must be a string")
    if len(encoded.encode("utf-8")) > MAX_INPUT_BYTES * 4:
        raise PayloadLabError("Encoded payload exceeds the envelope size limit")
    if _sha256(encoded) != envelope.get("encoded_sha256"):
        raise PayloadLabError("Encoded payload integrity check failed")
    chain = _parse_chain(envelope.get("encoding_chain"))
    decoded = encoded
    for transform in reversed(chain):
        decoded = DECODERS[transform](decoded)
    _check_text(decoded)
    if _sha256(decoded) != envelope.get("plaintext_sha256"):
        raise PayloadLabError("Decoded text integrity check failed")
    content_type = envelope.get("content_type")
    if content_type == "application/json":
        try:
            json.loads(decoded)
        except json.JSONDecodeError as exc:
            raise PayloadLabError("Decoded content is not valid JSON") from exc
    return decoded


def parse_chain_argument(value: str) -> list[str]:
    if not isinstance(value, str) or not value.strip():
        raise PayloadLabError("Transform chain cannot be empty")
    return _parse_chain([part for part in re.split(r"[,\s]+", value.strip()) if part])


def load_text_file(path: Path) -> tuple[str, str]:
    """Read only small, explicitly text-oriented file extensions."""
    if path.suffix.lower() not in {".txt", ".json", ".csv", ".md"}:
        raise PayloadLabError("Only .txt, .json, .csv, and .md input files are supported")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise PayloadLabError(f"Cannot read input file: {exc}") from exc
    if len(raw) > MAX_INPUT_BYTES:
        raise PayloadLabError(f"Input file exceeds the {MAX_INPUT_BYTES}-byte size limit")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise PayloadLabError("Input file must contain UTF-8 text, not binary data") from exc
    _check_text(text)
    content_type = {
        ".json": "application/json",
        ".csv": "text/csv",
        ".md": "text/markdown",
    }.get(path.suffix.lower(), "text/plain")
    return text, content_type
