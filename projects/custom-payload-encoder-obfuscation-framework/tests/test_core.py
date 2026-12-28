import json
from pathlib import Path

import pytest

from payload_lab.core import (
    MAX_INPUT_BYTES,
    PayloadLabError,
    decode_envelope,
    encode_text,
    load_text_file,
    parse_chain_argument,
)


@pytest.mark.parametrize(
    "chain",
    [
        ["base64"],
        ["urlsafe-base64", "rot13"],
        ["hex", "reverse", "base64"],
        ["percent", "rot13", "hex"],
    ],
)
def test_transform_chains_round_trip(chain):
    original = "Safe test data: Bengaluru / UTF-8 ✓"
    envelope = encode_text(original, chain)
    assert decode_envelope(envelope) == original


def test_json_content_type_is_validated_and_preserved():
    payload = '{"event":"usb_connected","device":"fixture-01"}'
    envelope = encode_text(payload, ["base64", "rot13"], "application/json")
    assert json.loads(decode_envelope(envelope)) == json.loads(payload)


def test_invalid_json_is_rejected():
    with pytest.raises(PayloadLabError):
        encode_text("{not-json}", ["base64"], "application/json")


def test_payload_modification_is_detected():
    envelope = encode_text("example", ["base64"])
    envelope["encoded_payload"] += "A"
    with pytest.raises(PayloadLabError, match="integrity"):
        decode_envelope(envelope)


def test_unknown_transform_is_rejected():
    with pytest.raises(PayloadLabError, match="Unsupported"):
        parse_chain_argument("base64,unknown")


def test_empty_chain_is_rejected():
    with pytest.raises(PayloadLabError):
        parse_chain_argument("  ")


def test_chain_limit_is_enforced():
    with pytest.raises(PayloadLabError, match="eight"):
        encode_text("x", ["rot13"] * 9)


def test_nul_character_is_rejected():
    with pytest.raises(PayloadLabError, match="NUL"):
        encode_text("a\x00b", ["base64"])


def test_text_file_input_and_content_type(tmp_path: Path):
    path = tmp_path / "sample.json"
    path.write_text('{"safe":true}', encoding="utf-8")
    text, content_type = load_text_file(path)
    assert content_type == "application/json"
    assert json.loads(text) == {"safe": True}


def test_binary_or_executable_extension_is_rejected(tmp_path: Path):
    path = tmp_path / "program.exe"
    path.write_bytes(b"MZ\x00binary")
    with pytest.raises(PayloadLabError, match="Only .txt"):
        load_text_file(path)


def test_non_utf8_text_file_is_rejected(tmp_path: Path):
    path = tmp_path / "sample.txt"
    path.write_bytes(bytes([255, 254, 0]))
    with pytest.raises(PayloadLabError, match="UTF-8"):
        load_text_file(path)


def test_envelope_scope_is_mandatory():
    envelope = encode_text("sample", ["hex"])
    envelope["safety_scope"] = "EXECUTABLE"
    with pytest.raises(PayloadLabError, match="safety scope"):
        decode_envelope(envelope)


def test_oversized_text_is_rejected():
    with pytest.raises(PayloadLabError, match="size limit"):
        encode_text("x" * (MAX_INPUT_BYTES + 1), ["base64"])
