"""Bitcoin Price Call: One Number, One Case.

Writes the forecast entry to <MAKEFUN_OUTPUT_DIR>/entry.txt.
The entry is a single fixed text: one specific BTC/USD price for
21:00 WIB (14:00 UTC) on 5 December 2026, with its reasoning.
"""

import os
import stat

ENTRY = (
    "BTC/USD $54,000 at 21:00 WIB on 5 Dec 2026. "
    "After the 11.9% one-day slide to $52,332, the fall stalled just above $52,000, "
    "and the bounce retests $54,000, the level broken on the way down. "
    "If $52,000 breaks, the call fails and $50,000 comes next."
)

# Gate: entry.txt must be UTF-8 text of 1 to 280 characters.
MAX_ENTRY_CHARS = 280


def main() -> None:
    if not 1 <= len(ENTRY) <= MAX_ENTRY_CHARS:
        raise SystemExit(
            f"ENTRY is {len(ENTRY)} characters; gate requires 1-{MAX_ENTRY_CHARS}"
        )
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    # Write atomically so a crash can never leave a partial entry.txt.
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY)
    os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    os.replace(tmp_path, path)
    print(ENTRY)


if __name__ == "__main__":
    main()
