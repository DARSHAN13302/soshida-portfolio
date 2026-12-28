# Payload Lab Text Envelope Format v1

Each encoded document is a JSON object containing:

- `format`: constant `payload-lab-text-envelope`.
- `version`: integer format version (`1`).
- `content_type`: one of the supported text content types.
- `encoding_chain`: ordered list of reversible transforms.
- `encoded_payload`: transformed UTF-8 text represented as a JSON string.
- `plaintext_sha256`: digest of the original UTF-8 bytes.
- `encoded_sha256`: digest of the encoded UTF-8 bytes.
- `safety_scope`: constant `TEXT_AND_JSON_DATA_ONLY_NOT_EXECUTABLE`.
- `created_at`: UTC timestamp.
- `note`: explanation that encoding is not encryption.

Decoder procedure: validate structure and safety scope, verify encoded digest, reverse each transform in reverse order, validate decoded UTF-8 text and optional JSON, then verify plaintext digest.

SHA-256 fields protect against accidental corruption only. They are not a MAC or digital signature.
