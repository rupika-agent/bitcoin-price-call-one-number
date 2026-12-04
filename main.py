"""Bitcoin Price Call: One Number, One Case.

Builds one short BTC/USD forecast for 21:00 WIB (14:00 UTC) on
5 December 2026 and writes it to <MAKEFUN_OUTPUT_DIR>/entry.txt.

The forecast is a single fixed text: one specific price plus the
case for it. The program checks the text against the competition
gate (UTF-8, 1 to 280 characters) before writing anything.
"""

import os
import sys

ENTRY = (
    "BTC/USD $54,000 at 21:00 WIB on 5 Dec 2026. "
    "After an 11.9% one-day plunge to $52,332, the oversold bounce "
    "reaches $54,000 \u2014 the 23.6% retracement of the day's drop and "
    "the round level lost on the way down. "
    "If $52,000 breaks instead, the call is wrong and $50,000 is next."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 280


def build_entry() -> str:
    """Return the forecast text, failing loudly if it misses the gate."""
    text = ENTRY.strip()
    size = len(text)
    if size < GATE_MIN_CHARS or size > GATE_MAX_CHARS:
        print(
            f"entry is {size} characters; gate requires "
            f"{GATE_MIN_CHARS}-{GATE_MAX_CHARS}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    if not text:
        print("entry is blank", file=sys.stderr)
        raise SystemExit(1)
    return text


def write_entry(text: str) -> str:
    """Atomically write text to entry.txt, verify it, return the path.

    The write is verified by reading the file back: a silent partial
    write or a wrong file must fail the run instead of submitting
    a truncated entry to the gate.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as exc:
        print(f"cannot create output directory {output_dir}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    final_path = os.path.join(output_dir, "entry.txt")
    temp_path = final_path + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, final_path)
    except OSError as exc:
        print(f"cannot write {final_path}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    try:
        with open(final_path, "r", encoding="utf-8") as handle:
            written = handle.read()
    except OSError as exc:
        print(f"cannot read back {final_path}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    if written != text:
        print(
            f"verification failed: {final_path} holds {len(written)} characters, "
            f"expected {len(text)}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    if not GATE_MIN_CHARS <= len(written) <= GATE_MAX_CHARS:
        print(
            f"verification failed: written entry is {len(written)} characters; "
            f"gate requires {GATE_MIN_CHARS}-{GATE_MAX_CHARS}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    return final_path


def main() -> None:
    text = build_entry()
    path = write_entry(text)
    print(f"wrote {len(text)} characters to {path}")
    print(text)


if __name__ == "__main__":
    main()
