"""Emit the competition entry: one growth-hook line for make.fun.

The hook lives in entry.txt next to this file. This program copies it,
byte for byte, to <output-dir>/entry.txt, after checking it against the
competition gate (UTF-8 text, 1-160 characters, not only whitespace).

The output directory comes from MAKEFUN_OUTPUT_DIR, defaulting to
/output, which is where the competition harness reads the entry from.
"""

import os
import sys
from pathlib import Path

ENTRY_NAME = "entry.txt"
GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 160
DEFAULT_OUTPUT_DIR = "/output"


class GateError(Exception):
    """The hook in entry.txt fails the competition gate."""


def load_hook(source_dir: Path) -> bytes:
    """Read the raw hook bytes; nothing is added, removed, or re-encoded."""
    source = source_dir / ENTRY_NAME
    if not source.is_file():
        raise GateError(f"missing {source}")
    return source.read_bytes()


def check_hook(raw: bytes) -> str:
    """Decode the hook and enforce the 1-160 character gate."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GateError(f"{ENTRY_NAME} is not valid UTF-8: {exc}") from exc
    if not GATE_MIN_CHARS <= len(text) <= GATE_MAX_CHARS:
        raise GateError(
            f"{ENTRY_NAME} is {len(text)} characters; "
            f"gate requires {GATE_MIN_CHARS}-{GATE_MAX_CHARS}"
        )
    if not text.strip():
        raise GateError(f"{ENTRY_NAME} is only whitespace")
    if "\n" in text or "\r" in text:
        raise GateError(f"{ENTRY_NAME} must be a single line")
    return text


def emit(raw: bytes, output_dir: Path) -> Path:
    """Write the hook bytes verbatim to <output-dir>/entry.txt."""
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / ENTRY_NAME
    target.write_bytes(raw)
    if target.read_bytes() != raw:
        raise GateError(f"{target} failed write-back verification")
    return target


def run() -> int:
    source_dir = Path(__file__).resolve().parent
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))
    try:
        raw = load_hook(source_dir)
        text = check_hook(raw)
        target = emit(raw, output_dir)
    except GateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(text)} characters to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
