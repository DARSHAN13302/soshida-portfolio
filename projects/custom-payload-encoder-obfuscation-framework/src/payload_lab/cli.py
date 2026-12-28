"""Command-line interface for the data-only Payload Encoder & Obfuscation Lab."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .core import PayloadLabError, decode_envelope, encode_text, load_text_file, parse_chain_argument


def _read_envelope(path: Path) -> dict[str, Any]:
    try:
        raw = path.read_text(encoding="utf-8")
        value = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PayloadLabError(f"Cannot read a valid JSON envelope: {exc}") from exc
    if not isinstance(value, dict):
        raise PayloadLabError("Envelope root must be a JSON object")
    return value


def _write_text(value: str, output: str | None) -> None:
    if output:
        Path(output).write_text(value, encoding="utf-8")
    else:
        print(value)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="payload-lab",
        description="Encode and reverse-obfuscate non-executable UTF-8 text/JSON test data only",
    )
    parser.add_argument("--version", action="version", version=f"Payload Lab {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    encode = sub.add_parser("encode", help="Encode text or an explicitly text-oriented file")
    source = encode.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="UTF-8 text (not shellcode or an executable payload)")
    source.add_argument("--file", type=Path, help="Input .txt, .json, .csv, or .md file")
    encode.add_argument("--chain", default="base64,rot13", help="Comma-separated transforms")
    encode.add_argument("--content-type", choices=["text/plain", "application/json", "text/csv", "text/markdown"])
    encode.add_argument("--output", help="Output envelope JSON path")

    decode = sub.add_parser("decode", help="Decode and verify a Payload Lab JSON envelope")
    decode.add_argument("--input", type=Path, required=True, help="Envelope JSON path")
    decode.add_argument("--output", help="Decoded UTF-8 text output path")

    args = parser.parse_args(argv)
    try:
        if args.command == "encode":
            if args.file:
                text, detected_type = load_text_file(args.file)
                content_type = args.content_type or detected_type
            else:
                text = args.text
                content_type = args.content_type or "text/plain"
            envelope = encode_text(text, parse_chain_argument(args.chain), content_type)
            rendered = json.dumps(envelope, indent=2, sort_keys=True) + "\n"
            if args.output:
                Path(args.output).write_text(rendered, encoding="utf-8")
            else:
                print(rendered, end="")
            return 0
        if args.command == "decode":
            decoded = decode_envelope(_read_envelope(args.input))
            _write_text(decoded, args.output)
            return 0
    except (PayloadLabError, OSError) as exc:
        print(f"payload-lab: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
